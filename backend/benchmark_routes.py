import json

from shapely.geometry import shape

from app.services.route_thermal import (
    match_route_to_heatmap,
    calculate_distance_weighted_temperature,
    calculate_thermal_exposure_score,
)


# ---------------------------------------------------------
# Load FortyGuard heatmap
# ---------------------------------------------------------

with open(
    "heatmap_test.json",
    "r",
    encoding="utf-8",
) as f:

    data = json.load(f)


heatmap_features = data["result"]["map_data"]["features"]


# ---------------------------------------------------------
# Existing cool route
# ---------------------------------------------------------

cool_route = [
    [-74.0168, 40.7068],
    [-74.0158, 40.7072],
    [-74.0148, 40.7076],
]


# ---------------------------------------------------------
# Build hot route from actual hottest cells
# ---------------------------------------------------------

sorted_features = sorted(
    heatmap_features,
    key=lambda feature: feature["properties"]["average_temperature"],
    reverse=True,
)


hot_features = sorted_features[:10]


hot_route = []

for feature in hot_features:

    geometry = shape(feature["geometry"])

    centroid = geometry.centroid

    hot_route.append([
        centroid.x,
        centroid.y,
    ])


# The hottest tiles were listed north → south.
# Reverse them so the route travels south → north.
hot_route.reverse()


# ---------------------------------------------------------
# Analyze a route
# ---------------------------------------------------------

def analyze_route(name, coordinates):

    matches = match_route_to_heatmap(
        coordinates,
        heatmap_features,
    )

    weighted_temperature = (
        calculate_distance_weighted_temperature(
            matches
        )
    )

    thermal_score = (
        calculate_thermal_exposure_score(
            matches,
            heatmap_features,
        )
    )

    print()
    print("=" * 55)
    print(name)
    print("=" * 55)

    print(
        f"Thermal cells intersected: "
        f"{len(matches)}"
    )

    print(
        f"Weighted temperature: "
        f"{weighted_temperature:.2f}°C"
    )

    if thermal_score:

        print(
            f"Thermal score: "
            f"{thermal_score['score']:.2f}/100"
        )

        print(
            f"Peak temperature: "
            f"{thermal_score['peak_temperature']:.2f}°C"
        )

        print(
            f"Hot exposure: "
            f"{thermal_score['hot_distance_m']:.2f} m"
        )

        print(
            f"Analyzed distance: "
            f"{thermal_score['total_analyzed_distance_m']:.2f} m"
        )


# ---------------------------------------------------------
# Run benchmark
# ---------------------------------------------------------

print()
print("CoolRoute Thermal Benchmark")
print("============================")


analyze_route(
    "COOL ROUTE",
    cool_route,
)


analyze_route(
    "HOT ROUTE",
    hot_route,
)