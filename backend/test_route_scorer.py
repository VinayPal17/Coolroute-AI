import json

from app.services.routing import get_route
from app.services.route_analyzer import analyze_route
from app.services.route_scorer import score_routes


START = [
    -74.016484,
    40.706618,
]

END = [
    -74.003872,
    40.717539,
]


# ---------------------------------------------------------
# Load heatmap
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
# Get routes
# ---------------------------------------------------------

print()
print("CoolRoute Mobility-Aware Scoring")
print("================================")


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


# ---------------------------------------------------------
# Analyze routes
# ---------------------------------------------------------

analyzed_routes = []


for index, route in enumerate(
    routes,
    start=1,
):

    analyzed = analyze_route(
        route=route,
        heatmap_features=heatmap_features,
        route_id=f"route_{index}",
    )

    analyzed_routes.append(
        analyzed
    )


# ---------------------------------------------------------
# Score for different mobility types
# ---------------------------------------------------------

for vehicle in [
    "walking",
    "bicycle",
    "car",
    "truck",
]:

    print()
    print("=" * 55)
    print(
        f"Vehicle profile: {vehicle.upper()}"
    )
    print("=" * 55)

    ranked_routes = score_routes(
        analyzed_routes,
        vehicle=vehicle,
    )

    for route in ranked_routes:

        scoring = route["scoring"]

        thermal = route["thermal"]

        print()
        print(
            f"Rank {scoring['rank']}: "
            f"{route['route_id']}"
        )

        print(
            f"  Time: "
            f"{route['duration_min']:.2f} min"
        )

        print(
            f"  Distance: "
            f"{route['distance_m']:.2f} m"
        )

        print(
            f"  Thermal: "
            f"{thermal['score']:.2f}/100"
        )

        print(
            f"  Thermal cost: "
            f"{scoring['thermal_cost']:.2f}"
        )

        print(
            f"  Time cost: "
            f"{scoring['time_cost']:.2f}"
        )

        print(
            f"  Distance cost: "
            f"{scoring['distance_cost']:.2f}"
        )

        print(
            f"  Final score: "
            f"{scoring['final_score']:.2f}"
        )