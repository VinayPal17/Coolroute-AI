import json


with open(
    "heatmap_test.json",
    "r",
    encoding="utf-8"
) as f:
    data = json.load(f)


features = data["result"]["map_data"]["features"]


sorted_features = sorted(
    features,
    key=lambda feature: feature["properties"]["average_temperature"],
    reverse=True,
)


print("CoolRoute Heatmap Temperature Ranking")
print("======================================")

for feature in sorted_features[:10]:

    properties = feature["properties"]

    print(
        f"Tile {properties['tile_id']} | "
        f"Temperature: "
        f"{properties['average_temperature']:.4f}°C"
    )