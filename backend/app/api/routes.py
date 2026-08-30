from datetime import datetime

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator

from app.services.routing import get_route
from app.services.route_parser import parse_routes
from app.services.aoi import build_route_aoi
from app.services.heatmap import get_heatmap_features
from app.services.route_thermal_analyzer import (
    analyze_route_thermal,
)
from app.services.scored_route_engine import (
    score_route_objects,
)
from app.services.recommendation import (
    build_recommendation,
)
from app.services.agent_context import (
    build_agent_context,
)
from app.services.agent import (
    run_route_agent,
)
from app.services.intent import (
    interpret_user_intent,
)


router = APIRouter(
    prefix="/api",
    tags=["routes"],
)



class RouteRequest(BaseModel):

    start: list[float] = Field(
        ...,
        min_length=2,
        max_length=2,
        description="Start coordinate as [longitude, latitude]",
    )

    end: list[float] = Field(
        ...,
        min_length=2,
        max_length=2,
        description="End coordinate as [longitude, latitude]",
    )

    vehicle: str = "walking"

    priority: str = "balanced"

    max_extra_minutes: float | None = None

    user_message: str | None = None

    departure: datetime = Field(
        default_factory=datetime.now
    )

    @field_validator("vehicle")
    @classmethod
    def validate_vehicle(cls, value):
        allowed = {
            "walking",
            "bicycle",
            "car",
            "truck",
        }

        if value not in allowed:
            raise ValueError(
                f"Unsupported vehicle: {value}. "
                f"Allowed values: {sorted(allowed)}"
            )

        return value

    @field_validator("priority")
    @classmethod
    def validate_priority(cls, value):
        allowed = {
            "coolest",
            "balanced",
            "fastest",
        }

        if value not in allowed:
            raise ValueError(
                f"Unsupported priority: {value}. "
                f"Allowed values: {sorted(allowed)}"
            )

        return value

    @field_validator("max_extra_minutes")
    @classmethod
    def validate_extra_time(cls, value):
        if value is not None and value < 0:
            raise ValueError(
                "max_extra_minutes cannot be negative."
            )

        return value

    @field_validator("start", "end")
    @classmethod
    def validate_coordinates(cls, value):

        longitude, latitude = value

        if not -180 <= longitude <= 180:
            raise ValueError(
                "Longitude must be between -180 and 180."
            )

        if not -90 <= latitude <= 90:
            raise ValueError(
                "Latitude must be between -90 and 90."
            )

        return value

    def model_post_init(self, __context):
        if self.start == self.end:
            raise ValueError(
                "Start and end coordinates cannot be identical."
            )

def get_thermal_level(temperature):
    """
    Convert weighted temperature into a simple
    human-readable thermal level.
    """

    if temperature is None:
        return "unknown"

    if temperature < 25:
        return "cool"

    if temperature < 30:
        return "warm"

    if temperature < 35:
        return "hot"

    return "very_hot"        

def serialize_route_geometry(geometry):
    """
    Convert route geometry into JSON-safe
    [longitude, latitude] coordinate pairs.
    """

    if geometry is None:
        return []

    # ------------------------------------------
    # GeoJSON geometry object
    # ------------------------------------------

    if isinstance(geometry, dict):

        coordinates = geometry.get("coordinates")

        if coordinates is None:
            raise ValueError(
                "Route geometry dictionary does not "
                "contain 'coordinates'."
            )

        return [
            [
                round(float(point[0]), 6),
                round(float(point[1]), 6),
            ]
            for point in coordinates
        ]

    # ------------------------------------------
    # Shapely LineString
    # ------------------------------------------

    if hasattr(geometry, "coords"):

        return [
            [
                round(float(lon), 6),
                round(float(lat), 6),
            ]
            for lon, lat in geometry.coords
        ]

    # ------------------------------------------
    # Already serialized coordinate list
    # ------------------------------------------

    if isinstance(geometry, (list, tuple)):

        return [
            [
                round(float(point[0]), 6),
                round(float(point[1]), 6),
            ]
            for point in geometry
        ]

    raise ValueError(
        f"Unsupported route geometry type: "
        f"{type(geometry).__name__}"
    )

@router.post("/route")
def calculate_route(
    request: RouteRequest,
):

    try:

        # ------------------------------------------
        # 0. Interpret optional user message
        # ------------------------------------------

        intent = interpret_user_intent(
            vehicle=request.vehicle,
            priority=request.priority,
            max_extra_minutes=request.max_extra_minutes,
            user_message=request.user_message,
        )

        vehicle = intent["vehicle"]
        priority = intent["priority"]
        max_extra_minutes = intent["max_extra_minutes"]

        print(
            f"DEBUG: interpreted vehicle = {vehicle}"
        )

        print(
            f"DEBUG: interpreted priority = {priority}"
        )

        print(
            f"DEBUG: interpreted max_extra_minutes = "
            f"{max_extra_minutes}"
        )        

        # ------------------------------------------
        # 1. Get ORS candidate routes
        # ------------------------------------------

        print(
            f"DEBUG: start = {request.start}"
        )

        print(
            f"DEBUG: end = {request.end}"
        )

        print(
            f"DEBUG: vehicle = {request.vehicle}"
        )

        print(
            f"DEBUG: departure = "
            f"{request.departure.date()} "
            f"{request.departure.time()}"
        )

        ors_response = get_route(
            start=request.start,
            end=request.end,
            vehicle=vehicle,
            alternatives=True,
        )

        routes = parse_routes(
            ors_response=ors_response,
            vehicle=vehicle,
        )

        print(
            f"DEBUG: ORS candidate routes = "
            f"{len(routes)}"
        )

        for route in routes:

            print(
                f"DEBUG: {route.route_id} | "
                f"{route.distance_m:.2f} m | "
                f"{route.duration_min:.2f} min"
            )

        if not routes:

            raise ValueError(
                "No routes were returned by ORS."
            )

        # ------------------------------------------
        # 2. Build AOI around candidate routes
        # ------------------------------------------

        route_geometries = [
            route.geometry
            for route in routes
        ]

        polygon_aoi = build_route_aoi(
            route_geometries
        )

        # ------------------------------------------
        # 3. Get FortyGuard thermal data
        # ------------------------------------------

        heatmap_features = get_heatmap_features(
            polygon_aoi=polygon_aoi,

            # IMPORTANT:
            # Use the API request instead of
            # hard-coded date/time.
            start_date=request.departure.strftime("%Y-%m-%d"),
            start_time=request.departure.strftime("%H:%M"),

            granularity=100,
        )

        print(
            f"CoolRoute: FortyGuard returned "
            f"{len(heatmap_features)} thermal cells"
        )

        # ------------------------------------------
        # 4. Analyze every route thermally
        # ------------------------------------------

        route_analyses = []

        for route in routes:

            thermal = analyze_route_thermal(
                route=route,
                heatmap_features=heatmap_features,
            )

            route_analyses.append(
                {
                    "route": route,
                    "thermal": thermal,
                }
            )

        print(
            f"DEBUG: route analyses = "
            f"{len(route_analyses)}"
        )

        # ------------------------------------------
        # 5. Score routes
        # ------------------------------------------

        print(
            f"DEBUG: max_extra_minutes = "
            f"{request.max_extra_minutes}"
        )

        scored_routes = score_route_objects(
            route_analyses=route_analyses,
            vehicle=vehicle,
            priority=priority,
            max_extra_minutes=max_extra_minutes,
        )

        if not scored_routes:

            raise ValueError(
                "No eligible routes were available."
            )

        # ------------------------------------------
        # 6. Recommended route
        # ------------------------------------------

        recommended = scored_routes[0]

        print(
            "DEBUG recommendation route_id =",
            recommended.route.route_id,
            type(recommended.route.route_id),
        )        

        recommendation = build_recommendation(
            scored_routes=scored_routes,
            recommended=recommended,
        )        

        agent_context = build_agent_context(
            scored_routes=scored_routes,
            recommended_route=recommended,
            vehicle=vehicle,
            priority=priority,
            max_extra_minutes=max_extra_minutes,
            departure=request.departure,
        )

        agent_decision = run_route_agent(
            agent_context=agent_context,
        )        


        # ------------------------------------------
        # 7. API response
        # ------------------------------------------

        return {

            "recommended_route": {
                "route_id":
                    recommended.route.route_id,

                "geometry":
                    serialize_route_geometry(
                        recommended.route.geometry
                    ),                    

                "distance_m":
                    round(
                        recommended.route.distance_m,
                        2,
                    ),

                "duration_min":
                    round(
                        recommended.route.duration_min,
                        2,
                    ),

                "thermal_score":
                    recommended.thermal.thermal_score,

                "weighted_temperature":
                    recommended.thermal.weighted_temperature,

                "thermal_level":
                    get_thermal_level(
                        recommended.thermal.weighted_temperature
                    ),

                "final_score":
                    round(
                        recommended.final_score,
                        2,
                    ),
            },

            "recommendation": recommendation,           

            "agent_context": agent_context, 

            "agent_decision": agent_decision,

            "request": {

                "vehicle":
                    vehicle,

                "priority":
                    priority,

                "max_extra_minutes":
                    max_extra_minutes,

                "user_message": request.user_message,                    

                "departure": {
                    "date":
                        request.departure.strftime("%Y-%m-%d"),

                    "time":
                        request.departure.strftime("%H:%M"),
                },
            },

            "routes": [

                {

                    "route_id":
                        item.route.route_id,

                    "geometry":
                        serialize_route_geometry(
                            item.route.geometry
                        ),

                    "vehicle":
                        item.route.vehicle,

                    "distance_m":
                        round(
                            item.route.distance_m,
                            2,
                        ),

                    "duration_min":
                        round(
                            item.route.duration_min,
                            2,
                        ),

                    "thermal": {

                        "weighted_temperature":
                            item.thermal.weighted_temperature,

                        "thermal_score":
                            item.thermal.thermal_score,

                        "thermal_level":
                            get_thermal_level(
                                item.thermal.weighted_temperature
                            ),    

                        "peak_temperature":
                            item.thermal.peak_temperature,

                        "hot_distance_m":
                            item.thermal.hot_distance_m,

                        "thermal_coverage_percent":
                            item.thermal.thermal_coverage_percent,

                        "matched_cells":
                            item.thermal.matched_cells,
                    },

                    "scoring": {

                        "rank":
                            item.rank,

                        "thermal_cost":
                            round(
                                item.thermal_cost,
                                2,
                            ),

                        "time_cost":
                            round(
                                item.time_cost,
                                2,
                            ),

                        "distance_cost":
                            round(
                                item.distance_cost,
                                2,
                            ),

                        "final_score":
                            round(
                                item.final_score,
                                2,
                            ),

                        "extra_time_minutes":
                            round(
                                item.extra_time_minutes,
                                2,
                            ),
                    },
                }

                for item in scored_routes

            ],
        }

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )