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
# Get routes
# ---------------------------------------------------------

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
# Analyze thermal exposure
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
# Decision scenarios
# ---------------------------------------------------------

scenarios = [
    {
        "vehicle": "walking",
        "priority": "coolest",
        "max_extra_minutes": 1,
    },

    {
        "vehicle": "walking",
        "priority": "balanced",
        "max_extra_minutes": 2,
    },

    {
        "vehicle": "walking",
        "priority": "fastest",
        "max_extra_minutes": 1,
    },

    {
        "vehicle": "walking",
        "priority": "coolest",
        "max_extra_minutes": 5,
    },
]


# ---------------------------------------------------------
# Run scenarios
# ---------------------------------------------------------

for scenario in scenarios:

    print()
    print("=" * 60)

    print(
        "Scenario:"
    )

    print(
        f"  Vehicle: "
        f"{scenario['vehicle']}"
    )

    print(
        f"  Priority: "
        f"{scenario['priority']}"
    )

    print(
        f"  Max extra time: "
        f"+{scenario['max_extra_minutes']} min"
    )

    print("=" * 60)

    ranked = score_routes(
        analyzed_routes,
        vehicle=scenario["vehicle"],
        priority=scenario["priority"],
        max_extra_minutes=scenario[
            "max_extra_minutes"
        ],
    )

    if not ranked:

        print(
            "No eligible routes."
        )

        continue

    # -----------------------------------------------------
    # Recommended route
    # -----------------------------------------------------

    recommended = ranked[0]

    print()
    print(
        "RECOMMENDED ROUTE:"
    )

    print(
        f"  {recommended['route_id']}"
    )

    print(
        f"  Time: "
        f"{recommended['duration_min']:.2f} min"
    )

    print(
        f"  Distance: "
        f"{recommended['distance_m']:.2f} m"
    )

    print(
        f"  Thermal score: "
        f"{recommended['thermal']['score']:.2f}/100"
    )

    print(
        f"  Final score: "
        f"{recommended['scoring']['final_score']:.2f}"
    )

    print(
        f"  Extra time: "
        f"{recommended['scoring']['extra_time_minutes']:.2f} min"
    )

    # -----------------------------------------------------
    # All eligible routes
    # -----------------------------------------------------

    print()
    print(
        "Eligible routes:"
    )

    for route in ranked:

        print(
            f"  Rank {route['scoring']['rank']}: "
            f"{route['route_id']} | "
            f"{route['duration_min']:.2f} min | "
            f"thermal {route['thermal']['score']:.2f} | "
            f"score {route['scoring']['final_score']:.2f}"
        )