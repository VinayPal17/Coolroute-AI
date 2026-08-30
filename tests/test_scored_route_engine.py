import json

from app.services.routing import get_route
from app.services.route_parser import parse_routes
from app.services.route_thermal_analyzer import (
    analyze_route_thermal,
)
from app.services.scored_route_engine import (
    score_route_objects,
)


START = [
    -74.016484,
    40.706618,
]

END = [
    -74.003872,
    40.717539,
]


# ---------------------------------------------
# Load heatmap
# ---------------------------------------------

with open(
    "heatmap_test.json",
    "r",
    encoding="utf-8",
) as f:

    data = json.load(f)


heatmap_features = (
    data["result"]["map_data"]["features"]
)


# ---------------------------------------------
# Get routes
# ---------------------------------------------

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


# ---------------------------------------------
# Thermal analysis
# ---------------------------------------------

route_analyses = []

for route in routes:

    thermal = analyze_route_thermal(
        route,
        heatmap_features,
    )

    route_analyses.append(
        {
            "route": route,
            "thermal": thermal,
        }
    )


# ---------------------------------------------
# Score
# ---------------------------------------------

results = score_route_objects(
    route_analyses,

    vehicle="walking",

    priority="coolest",

    max_extra_minutes=1,
)


# ---------------------------------------------
# Display
# ---------------------------------------------

print()
print(
    "CoolRoute Scored Route Engine"
)
print("=" * 60)

for result in results:

    print()

    print(
        f"Rank {result.rank}: "
        f"{result.route.route_id}"
    )

    print(
        f"Time: "
        f"{result.route.duration_min:.2f} min"
    )

    print(
        f"Distance: "
        f"{result.route.distance_m:.2f} m"
    )

    print(
        f"Thermal: "
        f"{result.thermal.thermal_score:.2f}/100"
    )

    print(
        f"Thermal cost: "
        f"{result.thermal_cost:.2f}"
    )

    print(
        f"Time cost: "
        f"{result.time_cost:.2f}"
    )

    print(
        f"Distance cost: "
        f"{result.distance_cost:.2f}"
    )

    print(
        f"Final score: "
        f"{result.final_score:.2f}"
    )

    print(
        f"Extra time: "
        f"{result.extra_time_minutes:.2f} min"
    )