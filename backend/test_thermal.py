import json

from app.services.thermal import calculate_temperature_statistics


with open(
    "heatmap_test.json",
    "r",
    encoding="utf-8"
) as f:

    data = json.load(f)


features = data["result"]["map_data"]["features"]

stats = calculate_temperature_statistics(features)

print("CoolRoute Thermal Analysis")
print("==========================")

print(f"Cells analyzed: {stats['cell_count']}")
print(f"Minimum: {stats['minimum']:.2f}°C")
print(f"Maximum: {stats['maximum']:.2f}°C")
print(f"Mean: {stats['mean']:.2f}°C")