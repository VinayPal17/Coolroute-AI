from app.services.routing import get_route

from app.services.route_thermal import (
    match_route_to_heatmap,
    calculate_distance_weighted_temperature,
    calculate_thermal_exposure_score,
)

import json


# ---------------------------------------------------------
# Load existing FortyGuard heatmap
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
# Real origin / destination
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
# Get real walking route
# ---------------------------------------------------------

print()
print("CoolRoute Real Route + Thermal Analysis")
print("========================================")

print()
print("Getting pedestrian route...")


routing_result = get_route(
    start=START,
    end=END,
    vehicle="walking",
    alternatives=False,
)


features = routing_result.get(
    "features",
    []
)


if not features:

    raise RuntimeError(
        "No route returned by routing service."
    )


route = features[0]


# ---------------------------------------------------------
# Extract route information
# ---------------------------------------------------------

route_coordinates = (
    route["geometry"]["coordinates"]
)


summary = (
    route["properties"]["summary"]
)


route_distance = summary["distance"]

route_duration = summary["duration"]


print(
    f"Route distance: "
    f"{route_distance:.2f} m"
)


print(
    f"Route duration: "
    f"{route_duration / 60:.2f} min"
)


print(
    f"Route geometry points: "
    f"{len(route_coordinates)}"
)


# ---------------------------------------------------------
# Thermal analysis
# ---------------------------------------------------------

print()
print("Analyzing thermal exposure...")


matches = match_route_to_heatmap(
    route_coordinates,
    heatmap_features,
)


print(
    f"Thermal cells intersected: "
    f"{len(matches)}"
)


# ---------------------------------------------------------
# Calculate weighted temperature
# ---------------------------------------------------------

weighted_temperature = (
    calculate_distance_weighted_temperature(
        matches
    )
)


# ---------------------------------------------------------
# Calculate thermal score
# ---------------------------------------------------------

thermal_score = (
    calculate_thermal_exposure_score(
        matches,
        heatmap_features,
    )
)


# ---------------------------------------------------------
# Display results
# ---------------------------------------------------------

print()
print("CoolRoute Environmental Analysis")
print("=================================")


if weighted_temperature is not None:

    print(
        f"Weighted temperature: "
        f"{weighted_temperature:.2f}°C"
    )

else:

    print(
        "Weighted temperature: "
        "No thermal coverage"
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
        f"Thermal exposure distance: "
        f"{thermal_score['total_analyzed_distance_m']:.2f} m"
    )

    print(
        f"Hot exposure: "
        f"{thermal_score['hot_distance_m']:.2f} m"
    )

else:

    print(
        "Thermal score: "
        "Unable to calculate"
    )


# ---------------------------------------------------------
# Coverage
# ---------------------------------------------------------

if thermal_score:

    analyzed_distance = (
        thermal_score[
            "total_analyzed_distance_m"
        ]
    )

    coverage_percentage = (
        analyzed_distance
        / route_distance
        * 100
    )

    print(
        f"Thermal coverage: "
        f"{coverage_percentage:.2f}%"
    )