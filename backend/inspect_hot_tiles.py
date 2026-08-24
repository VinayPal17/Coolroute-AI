import json

from shapely.geometry import shape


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


print("CoolRoute Hot Tile Geometry")
print("============================")


for feature in sorted_features[:10]:

    properties = feature["properties"]

    geometry = shape(feature["geometry"])

    centroid = geometry.centroid

    min_x, min_y, max_x, max_y = geometry.bounds

    print(
        f"Tile {properties['tile_id']} | "
        f"Temp: {properties['average_temperature']:.4f}°C"
    )

    print(
        f"  Centroid: "
        f"[{centroid.x:.8f}, {centroid.y:.8f}]"
    )

    print(
        f"  Bounds: "
        f"[{min_x:.8f}, {min_y:.8f}] → "
        f"[{max_x:.8f}, {max_y:.8f}]"
    )