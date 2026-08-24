import json

from app.services.routing import get_route
from app.services.route_analyzer import analyze_route


# ---------------------------------------------------------
# Load FortyGuard heatmap
# ---------------------------------------------------------

with open(
    "heatmap_test.json",
    "r",
    encoding="utf-8",
) as f:

    data = json.load(f)


heatmap_features = (
    data["result"]["map_data"]["features"]
)


# ---------------------------------------------------------
# Origin / destination
# ---------------------------------------------------------

START = [
    -74.016484,
    40.706618,
]

END = [
    -74.003872,
    40.717539,
]


# ---------------------------------------------------------
# Get alternative walking routes
# ---------------------------------------------------------

print()
print("CoolRoute Multi-Route Thermal Analysis")
print("=======================================")

print()
print("Requesting walking routes...")


routing_result = get_route(
    start=START,
    end=END,
    vehicle="walking",
    alternatives=True,
)


routes = routing_result.get(
    "features",
    []
)


print(
    f"Routes returned: {len(routes)}"
)


# ---------------------------------------------------------
# Analyze every route
# ---------------------------------------------------------

analyzed_routes = []


for index, route in enumerate(
    routes,
    start=1,
):

    print()
    print(
        f"Analyzing Route {index}..."
    )

    result = analyze_route(
        route=route,
        heatmap_features=heatmap_features,
        route_id=f"route_{index}",
    )

    analyzed_routes.append(
        result
    )


# ---------------------------------------------------------
# Display results
# ---------------------------------------------------------

print()
print()
print("CoolRoute Route Comparison")
print("===========================")


for route in analyzed_routes:

    thermal = route["thermal"]

    print()
    print(
        f"Route: {route['route_id']}"
    )

    print(
        f"  Distance: "
        f"{route['distance_m']:.2f} m"
    )

    print(
        f"  Duration: "
        f"{route['duration_min']:.2f} min"
    )

    print(
        f"  Geometry points: "
        f"{route['geometry_points']}"
    )

    print(
        f"  Weighted temperature: "
        f"{thermal['weighted_temperature_c']:.2f}°C"
    )

    print(
        f"  Thermal score: "
        f"{thermal['score']:.2f}/100"
    )

    print(
        f"  Peak temperature: "
        f"{thermal['peak_temperature_c']:.2f}°C"
    )

    print(
        f"  Hot exposure: "
        f"{thermal['hot_exposure_m']:.2f} m"
    )

    print(
        f"  Thermal coverage: "
        f"{thermal['coverage_percent']:.2f}%"
    )