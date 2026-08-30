import json

from app.services.routing import get_route
from app.services.route_parser import parse_routes
from app.services.route_thermal_analyzer import (
    analyze_route_thermal,
)


START = [
    -74.016484,
    40.706618,
]

END = [
    -74.003872,
    40.717539,
]


# Load previously downloaded heatmap
with open(
    "heatmap_test.json",
    "r",
    encoding="utf-8",
) as f:

    data = json.load(f)


heatmap_features = (
    data["result"]["map_data"]["features"]
)


# Get walking routes
ors_response = get_route(
    start=START,
    end=END,
    vehicle="walking",
    alternatives=True,
)


routes = parse_routes(
    ors_response,
    vehicle="walking",
)


print()
print("CoolRoute Route Thermal Model")
print("=" * 60)


for route in routes:

    thermal = analyze_route_thermal(
        route,
        heatmap_features,
    )

    print()
    print(
        f"{route.route_id}"
    )

    print(
        f"Distance: "
        f"{route.distance_m:.2f} m"
    )

    print(
        f"Duration: "
        f"{route.duration_min:.2f} min"
    )

    print(
        f"Matched cells: "
        f"{thermal.matched_cells}"
    )

    print(
        f"Weighted temperature: "
        f"{thermal.weighted_temperature:.2f}°C"
    )

    print(
        f"Thermal score: "
        f"{thermal.thermal_score:.2f}/100"
    )

    print(
        f"Peak temperature: "
        f"{thermal.peak_temperature:.2f}°C"
    )

    print(
        f"Hot exposure: "
        f"{thermal.hot_distance_m:.2f} m"
    )

    print(
        f"Thermal coverage: "
        f"{thermal.thermal_coverage_percent:.2f}%"
    )