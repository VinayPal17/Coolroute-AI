import json

from app.services.route_thermal import (
    match_route_to_heatmap,
    calculate_distance_weighted_temperature,
    calculate_thermal_exposure_score,
)

with open(
    "heatmap_test.json",
    "r",
    encoding="utf-8"
) as f:

    data = json.load(f)


heatmap_features = data["result"]["map_data"]["features"]


# Test route crossing the heatmap area.
route_coordinates = [
    [-74.0168, 40.7068],
    [-74.0158, 40.7072],
    [-74.0148, 40.7076],
]


matches = match_route_to_heatmap(
    route_coordinates,
    heatmap_features
)

thermal_score = calculate_thermal_exposure_score(
    matches,
    heatmap_features,
)

route_temperature = (
    calculate_distance_weighted_temperature(matches)
)




print("CoolRoute Route/Thermal Matching")
print("================================")

print(f"Thermal cells intersected: {len(matches)}")

for match in matches:

    print(
        f"Tile {match['tile_id']} | "
        f"Temperature: "
        f"{match['average_temperature']:.2f}°C | "
        f"Route distance: "
        f"{match['intersection_distance_m']:.2f} m"
    )


print()

if route_temperature is not None:

    print(
        f"Distance-weighted route temperature: "
        f"{route_temperature:.2f}°C"
    )

else:

    print("Unable to calculate route temperature.")    

print()
print("CoolRoute Thermal Exposure")
print("==========================")

if thermal_score:

    print(
        f"Thermal Score: "
        f"{thermal_score['score']}/100"
    )

    print(
        f"Weighted Temperature: "
        f"{thermal_score['weighted_temperature']}°C"
    )

    print(
        f"Peak Temperature: "
        f"{thermal_score['peak_temperature']}°C"
    )

    print(
        f"Hot Exposure: "
        f"{thermal_score['hot_distance_m']} m"
    )

    print(
        f"Analyzed Distance: "
        f"{thermal_score['total_analyzed_distance_m']} m"
    )

else:

    print("Unable to calculate thermal exposure.")    