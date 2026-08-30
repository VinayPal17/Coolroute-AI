from app.services.fortyguard import (
    generate_heatmap,
)


polygon_aoi = {
    "type": "FeatureCollection",
    "features": [
        {
            "type": "Feature",
            "properties": {},
            "geometry": {
                "type": "Polygon",
                "coordinates": [[
                    [-74.0170, 40.7050],
                    [-74.0030, 40.7050],
                    [-74.0030, 40.7180],
                    [-74.0170, 40.7180],
                    [-74.0170, 40.7050],
                ]],
            },
        }
    ],
}


result = generate_heatmap(
    polygon_aoi=polygon_aoi,
    start_date="2026-08-24",
    start_time="12:00",
    granularity=100,
)


print()
print(
    "FortyGuard result received!"
)

print(
    "Result keys:",
    result.keys(),
)

map_data = result.get(
    "map_data",
    {},
)

stats_data = result.get(
    "stats_data",
    {},
)

print(
    "Map data type:",
    map_data.get("type")
)

print(
    "Number of features:",
    len(
        map_data.get(
            "features",
            []
        )
    )
)

print(
    "Stats keys:",
    stats_data.keys()
)