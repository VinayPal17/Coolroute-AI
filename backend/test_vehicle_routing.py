from app.services.routing import get_route


START = [
    -74.016484,
    40.706618,
]

END = [
    -74.003872,
    40.717539,
]


VEHICLES = [
    "walking",
    "bicycle",
    "car",
    "truck",
]


print()
print("CoolRoute Vehicle Routing Test")
print("=" * 50)


for vehicle in VEHICLES:

    print()
    print(f"Vehicle: {vehicle.upper()}")
    print("-" * 50)

    try:

        result = get_route(
            start=START,
            end=END,
            vehicle=vehicle,
            alternatives=True,
        )

        routes = result.get(
            "features",
            []
        )

        print(
            f"Routes returned: {len(routes)}"
        )

        for index, route in enumerate(
            routes,
            start=1,
        ):

            properties = route.get(
                "properties",
                {}
            )

            summary = properties.get(
                "summary",
                {}
            )

            distance = (
                summary.get("distance", 0)
            )

            duration = (
                summary.get("duration", 0)
            )

            print(
                f"Route {index}: "
                f"{distance:.2f} m | "
                f"{duration / 60:.2f} min"
            )

    except Exception as e:

        print(
            f"ERROR: {e}"
        )