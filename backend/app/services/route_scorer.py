from app.services.preferences import (
    get_preferences,
    apply_time_tolerance,
)


def normalize(value, minimum, maximum):
    """
    Normalize a value to 0-100.

    Lower raw values are better.
    """

    if maximum == minimum:
        return 0.0

    return (
        (value - minimum)
        / (maximum - minimum)
        * 100
    )


def score_routes(
    routes,
    vehicle="walking",
    priority="balanced",
    max_extra_minutes=None,
):
    """
    Filter and rank candidate routes.

    Pipeline:

        1. Get user preferences
        2. Apply time tolerance
        3. Normalize route metrics
        4. Calculate weighted score
        5. Rank routes
    """

    if not routes:
        return []

    # -----------------------------------------------------
    # Get dynamic user preferences
    # -----------------------------------------------------

    preferences = get_preferences(
        vehicle=vehicle,
        priority=priority,
    )

    # -----------------------------------------------------
    # Remove routes without thermal analysis
    # -----------------------------------------------------

    valid_routes = [
        route
        for route in routes
        if route["thermal"]["score"] is not None
    ]

    if not valid_routes:
        return []

    # -----------------------------------------------------
    # Apply time constraint FIRST
    # -----------------------------------------------------

    eligible_routes = apply_time_tolerance(
        valid_routes,
        max_extra_minutes=max_extra_minutes,
    )

    # -----------------------------------------------------
    # Calculate metric ranges
    # -----------------------------------------------------

    durations = [
        route["duration_min"]
        for route in eligible_routes
    ]

    distances = [
        route["distance_m"]
        for route in eligible_routes
    ]

    thermal_scores = [
        route["thermal"]["score"]
        for route in eligible_routes
    ]

    min_duration = min(durations)
    max_duration = max(durations)

    min_distance = min(distances)
    max_distance = max(distances)

    min_thermal = min(thermal_scores)
    max_thermal = max(thermal_scores)

    # -----------------------------------------------------
    # Score eligible routes
    # -----------------------------------------------------

    scored_routes = []

    for route in eligible_routes:

        time_cost = normalize(
            route["duration_min"],
            min_duration,
            max_duration,
        )

        distance_cost = normalize(
            route["distance_m"],
            min_distance,
            max_distance,
        )

        thermal_cost = normalize(
            route["thermal"]["score"],
            min_thermal,
            max_thermal,
        )

        final_score = (
            preferences["thermal_weight"]
            * thermal_cost

            +

            preferences["time_weight"]
            * time_cost

            +

            preferences["distance_weight"]
            * distance_cost
        )

        extra_time = (
            route["duration_min"]
            - min_duration
        )

        scored_route = {
            **route,

            "scoring": {

                "vehicle":
                    vehicle,

                "priority":
                    priority,

                "max_extra_minutes":
                    max_extra_minutes,

                "thermal_cost":
                    thermal_cost,

                "time_cost":
                    time_cost,

                "distance_cost":
                    distance_cost,

                "final_score":
                    final_score,

                "extra_time_minutes":
                    extra_time,

                "eligible":
                    True,
            },
        }

        scored_routes.append(
            scored_route
        )

    # -----------------------------------------------------
    # Rank
    # -----------------------------------------------------

    scored_routes.sort(
        key=lambda route:
            route["scoring"]["final_score"]
    )

    # -----------------------------------------------------
    # Assign rank
    # -----------------------------------------------------

    for rank, route in enumerate(
        scored_routes,
        start=1,
    ):

        route["scoring"]["rank"] = rank

    return scored_routes