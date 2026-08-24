from dotenv import load_dotenv
from fortyguard import FortyGuardClient
import json


load_dotenv()

print("======================================")
print("   CoolRoute - FortyGuard Heatmap")
print("======================================")

client = FortyGuardClient()

# Small test area around Lower Manhattan, NYC
aoi = {
    "type": "FeatureCollection",
    "features": [
        {
            "type": "Feature",
            "properties": {},
            "geometry": {
                "type": "Polygon",
                "coordinates": [[
                    [-74.017, 40.705],
                    [-74.003, 40.705],
                    [-74.003, 40.718],
                    [-74.017, 40.718],
                    [-74.017, 40.705]
                ]]
            }
        }
    ]
}

print("\nRequesting FortyGuard heatmap...")
print("Location: Lower Manhattan, New York")
print("Granularity: 100 meters")

try:

    response = client.create_heatmap(
        polygon_aoi=aoi,

        # Use a date from the supported historical catalog.
        start_date="2024-07-15",

        # 14:00 local test snapshot.
        start_time="14:00",

        # 1 = single hour.
        filter_type=1,

        # Available values: 60, 80, 100 meters.
        granularity=100
    )

    print("\n✅ Heatmap generated successfully!")

    print("\nActivity ID:")
    print(response["activity_id"])

    # Extract GeoJSON heatmap
    heatmap = response["result"]["map_data"]

    print("\nNumber of thermal cells:")
    print(len(heatmap["features"]))

    print("\nFirst thermal cell:")
    print(json.dumps(
        heatmap["features"][0],
        indent=2
    ))

    # Save complete result
    with open(
        "heatmap_test.json",
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            response,
            f,
            indent=2
        )

    print("\n💾 Saved complete response to:")
    print("heatmap_test.json")

except Exception as e:

    print("\n❌ Heatmap request failed.")
    print(type(e).__name__)
    print(e)