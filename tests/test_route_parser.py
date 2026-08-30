from app.services.routing import get_route
from app.services.route_parser import parse_routes


START = [
    -74.016484,
    40.706618,
]

END = [
    -74.003872,
    40.717539,
]


vehicles = [
    "walking",
    "bicycle",
    "car",
    "truck",
]


print()
print("CoolRoute Route Parser Test")
print("=" * 60)


for vehicle in vehicles:

    print()
    print(
        f"Vehicle: {vehicle.upper()}"
    )

    ors_response = get_route(
        start=START,
        end=END,
        vehicle=vehicle,
        alternatives=True,
    )

    routes = parse_routes(
        ors_response,
        vehicle=vehicle,
    )

    print(
        f"Routes parsed: {len(routes)}"
    )

    for route in routes:

        print(
            f"  {route.route_id} | "
            f"{route.vehicle} | "
            f"{route.distance_m:.2f} m | "
            f"{route.duration_min:.2f} min"
        )