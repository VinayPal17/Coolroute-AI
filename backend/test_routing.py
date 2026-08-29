from app.services.routing import get_route


# New York coordinates.
# These are intentionally close together
# for a cheap development test.

START = [-74.016484, 40.706618]
END = [-74.003872, 40.717539]




print("CoolRoute Routing Test")
print("=======================")

print()
print("Vehicle: walking")

result = get_route(
    start=START,
    end=END,
    vehicle="walking",
    alternatives=False,
)


print()
print("ORS response received.")
print(
    "Top-level keys:",
    list(result.keys())
)


features = result.get("features", [])

print(
    "Number of routes:",
    len(features)
)


if features:

    route = features[0]

    properties = route.get(
        "properties",
        {}
    )

    summary = properties.get(
        "summary",
        {}
    )

    print()
    print(
        f"Distance: "
        f"{summary.get('distance', 0):.2f} m"
    )

    print(
        f"Duration: "
        f"{summary.get('duration', 0) / 60:.2f} min"
    )

    coordinates = (
        route["geometry"]["coordinates"]
    )

    print(
        f"Route geometry points: "
        f"{len(coordinates)}"
    )