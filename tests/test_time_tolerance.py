from app.services.preferences import (
    apply_time_tolerance,
)


routes = [
    {
        "route_id": "route_1",
        "duration_min": 22.59,
    },
    {
        "route_id": "route_2",
        "duration_min": 23.17,
    },
    {
        "route_id": "route_3",
        "duration_min": 25.67,
    },
]


for tolerance in [
    0,
    0.5,
    1,
    2,
    5,
]:

    filtered = apply_time_tolerance(
        routes,
        max_extra_minutes=tolerance,
    )

    print()
    print(
        f"Tolerance: "
        f"+{tolerance} minutes"
    )

    print(
        "Allowed routes:",
        [
            route["route_id"]
            for route in filtered
        ],
    )