from app.services.aoi import build_route_aoi


route_1 = {
    "type": "LineString",
    "coordinates": [
        [-74.016, 40.706],
        [-74.012, 40.709],
        [-74.008, 40.712],
    ],
}


route_2 = {
    "type": "LineString",
    "coordinates": [
        [-74.016, 40.706],
        [-74.013, 40.711],
        [-74.006, 40.714],
    ],
}


aoi = build_route_aoi(
    [
        route_1,
        route_2,
    ]
)


print("CoolRoute AOI")
print("==============")
print("Type:", aoi["type"])

print(
    "Coordinates:"
)

for point in aoi["coordinates"][0]:
    print(point)