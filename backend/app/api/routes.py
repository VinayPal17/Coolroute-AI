from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.routing import get_route
from app.services.route_parser import parse_routes
from app.services.route_thermal_analyzer import analyze_route_thermal
from app.services.scored_route_engine import score_route_objects


router = APIRouter(
    prefix="/api",
    tags=["routes"],
)


class RouteRequest(BaseModel):
    start: list[float] = Field(
        ...,
        description="[longitude, latitude]",
        min_length=2,
        max_length=2,
    )

    end: list[float] = Field(
        ...,
        description="[longitude, latitude]",
        min_length=2,
        max_length=2,
    )

    vehicle: str = Field(
        default="walking",
        description="walking | bicycle | car | truck",
    )

    priority: str = Field(
        default="balanced",
        description="coolest | balanced | fastest",
    )

    max_extra_minutes: float | None = Field(
        default=None,
        description="Maximum additional travel time allowed.",
    )


@router.post("/route")
def calculate_route(request: RouteRequest):

    try:

        # --------------------------------------------------
        # 1. Get alternative routes from ORS
        # --------------------------------------------------

        ors_response = get_route(
            start=request.start,
            end=request.end,
            vehicle=request.vehicle,
            alternatives=True,
        )

        # --------------------------------------------------
        # 2. Parse ORS routes into CoolRoute objects
        # --------------------------------------------------

        routes = parse_routes(
            ors_response=ors_response,
            vehicle=request.vehicle,
        )

        if not routes:
            raise HTTPException(
                status_code=404,
                detail="No routes were returned by OpenRouteService.",
            )

        # --------------------------------------------------
        # 3. Load thermal data
        # --------------------------------------------------

        # Temporary implementation:
        # use the heatmap_test.json generated during development.
        #
        # We will replace this with the live FortyGuard
        # service in the next step.

        import json
        from pathlib import Path

        heatmap_path = (
            Path(__file__).resolve().parents[2]
            / "heatmap_test.json"
        )

        if not heatmap_path.exists():
            raise HTTPException(
                status_code=500,
                detail="heatmap_test.json was not found.",
            )

        with open(
            heatmap_path,
            "r",
            encoding="utf-8",
        ) as file:

            heatmap_data = json.load(file)

        heatmap_features = (
            heatmap_data["result"]["map_data"]["features"]
        )

        # --------------------------------------------------
        # 4. Analyze thermal exposure
        # --------------------------------------------------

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

        # --------------------------------------------------
        # 5. Score routes
        # --------------------------------------------------

        scored_routes = score_route_objects(
            route_analyses=route_analyses,
            vehicle=request.vehicle,
            priority=request.priority,
            max_extra_minutes=request.max_extra_minutes,
        )

        if not scored_routes:
            raise HTTPException(
                status_code=404,
                detail="No eligible routes were found.",
            )

        # --------------------------------------------------
        # 6. Build API response
        # --------------------------------------------------

        recommendations = []

        for item in scored_routes:

            route = item.route
            thermal = item.thermal

            recommendations.append(
                {
                    "route_id": route.route_id,
                    "vehicle": route.vehicle,
                    "distance_m": round(
                        route.distance_m,
                        2,
                    ),
                    "duration_min": round(
                        route.duration_min,
                        2,
                    ),
                    "thermal": {
                        "weighted_temperature": (
                            thermal.weighted_temperature
                        ),
                        "thermal_score": (
                            thermal.thermal_score
                        ),
                        "peak_temperature": (
                            thermal.peak_temperature
                        ),
                        "hot_distance_m": (
                            thermal.hot_distance_m
                        ),
                        "thermal_coverage_percent": (
                            thermal.thermal_coverage_percent
                        ),
                        "matched_cells": (
                            thermal.matched_cells
                        ),
                    },
                    "scoring": {
                        "rank": item.rank,
                        "thermal_cost": round(
                            item.thermal_cost,
                            2,
                        ),
                        "time_cost": round(
                            item.time_cost,
                            2,
                        ),
                        "distance_cost": round(
                            item.distance_cost,
                            2,
                        ),
                        "final_score": round(
                            item.final_score,
                            2,
                        ),
                        "extra_time_minutes": round(
                            item.extra_time_minutes,
                            2,
                        ),
                    },
                }
            )

        recommended = scored_routes[0]

        return {
            "recommended_route": {
                "route_id": recommended.route.route_id,
                "distance_m": round(
                    recommended.route.distance_m,
                    2,
                ),
                "duration_min": round(
                    recommended.route.duration_min,
                    2,
                ),
                "thermal_score": (
                    recommended.thermal.thermal_score
                ),
                "weighted_temperature": (
                    recommended.thermal.weighted_temperature
                ),
                "final_score": round(
                    recommended.final_score,
                    2,
                ),
            },
            "request": {
                "vehicle": request.vehicle,
                "priority": request.priority,
                "max_extra_minutes": (
                    request.max_extra_minutes
                ),
            },
            "routes": recommendations,
        }

    except HTTPException:
        raise

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )