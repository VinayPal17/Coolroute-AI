from app.services.routing import get_route


START = [
    -74.016484,
    40.706618,
]

END = [
    -74.003872,
    40.717539,
]


print()
print("CoolRoute Alternative Route Test")
print("================================")


result = get_route(
    start=START,
    end=END,
    vehicle="walking",
    alternatives=True,
)


features = result.get(
    "features",
    []
)


print()
print(
    f"Routes returned: {len(features)}"
)


for index, route in enumerate(
    features,
    start=1,
):

    summary = (
        route["properties"]["summary"]
    )

    distance = summary["distance"]

    duration = summary["duration"]

    coordinates = (
        route["geometry"]["coordinates"]
    )

    print()
    print(
        f"Route {index}"
    )

    print(
        f"  Distance: "
        f"{distance:.2f} m"
    )

    print(
        f"  Duration: "
        f"{duration / 60:.2f} min"
    )

    print(
        f"  Geometry points: "
        f"{len(coordinates)}"
    )