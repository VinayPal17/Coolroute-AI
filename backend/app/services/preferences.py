DEFAULT_PREFERENCES = {
    "walking": {
        "thermal_weight": 0.55,
        "time_weight": 0.30,
        "distance_weight": 0.15,
    },

    "bicycle": {
        "thermal_weight": 0.45,
        "time_weight": 0.35,
        "distance_weight": 0.20,
    },

    "car": {
        "thermal_weight": 0.10,
        "time_weight": 0.65,
        "distance_weight": 0.25,
    },

    "truck": {
        "thermal_weight": 0.05,
        "time_weight": 0.70,
        "distance_weight": 0.25,
    },
}


PRIORITY_ADJUSTMENTS = {

    "coolest": {
        "thermal": 0.20,
        "time": -0.10,
        "distance": -0.10,
    },

    "balanced": {
        "thermal": 0.00,
        "time": 0.00,
        "distance": 0.00,
    },

    "fastest": {
        "thermal": -0.20,
        "time": 0.10,
        "distance": 0.10,
    },
}


def get_preferences(
    vehicle,
    priority="balanced",
):
    """
    Build user-specific scoring weights.
    """

    if vehicle not in DEFAULT_PREFERENCES:
        raise ValueError(
            f"Unsupported vehicle: {vehicle}"
        )

    if priority not in PRIORITY_ADJUSTMENTS:
        raise ValueError(
            f"Unsupported priority: {priority}"
        )

    base = DEFAULT_PREFERENCES[
        vehicle
    ]

    adjustment = PRIORITY_ADJUSTMENTS[
        priority
    ]

    thermal_weight = (
        base["thermal_weight"]
        + adjustment["thermal"]
    )

    time_weight = (
        base["time_weight"]
        + adjustment["time"]
    )

    distance_weight = (
        base["distance_weight"]
        + adjustment["distance"]
    )

    # ---------------------------------------------
    # Safety clamp
    # ---------------------------------------------

    thermal_weight = max(
        0.0,
        thermal_weight,
    )

    time_weight = max(
        0.0,
        time_weight,
    )

    distance_weight = max(
        0.0,
        distance_weight,
    )

    # ---------------------------------------------
    # Normalize weights so they sum to 1
    # ---------------------------------------------

    total = (
        thermal_weight
        + time_weight
        + distance_weight
    )

    return {
        "thermal_weight":
            thermal_weight / total,

        "time_weight":
            time_weight / total,

        "distance_weight":
            distance_weight / total,

        "vehicle":
            vehicle,

        "priority":
            priority,
    }

def apply_time_tolerance(
    routes,
    max_extra_minutes=None,
):
    """
    Filter routes according to the maximum
    additional travel time the user accepts.

    The fastest route is always used as the baseline.
    """

    if not routes:
        return []

    # ---------------------------------------------
    # Find fastest route
    # ---------------------------------------------

    fastest_time = min(
        route["duration_min"]
        for route in routes
    )

    # ---------------------------------------------
    # No constraint
    # ---------------------------------------------

    if max_extra_minutes is None:
        return routes

    if max_extra_minutes < 0:
        raise ValueError(
            "max_extra_minutes cannot be negative"
        )

    # ---------------------------------------------
    # Calculate allowed maximum time
    # ---------------------------------------------

    maximum_allowed_time = (
        fastest_time
        + max_extra_minutes
    )

    # ---------------------------------------------
    # Filter routes
    # ---------------------------------------------

    filtered_routes = []

    for route in routes:

        if (
            route["duration_min"]
            <= maximum_allowed_time
        ):

            filtered_routes.append(route)

    # ---------------------------------------------
    # Safety fallback
    #
    # The fastest route should always remain
    # available.
    # ---------------------------------------------

    if not filtered_routes:

        fastest_route = min(
            routes,
            key=lambda route:
                route["duration_min"]
        )

        filtered_routes = [
            fastest_route
        ]

    return filtered_routes    