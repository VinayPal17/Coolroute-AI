from app.services.preferences import (
    get_preferences,
    apply_time_tolerance,
)

from app.models.scored_route import ScoredRoute


def normalize(
    value,
    minimum,
    maximum,
):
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


def score_route_objects(
    route_analyses,
    vehicle="walking",
    priority="balanced",
    max_extra_minutes=None,
):
    """
    Score Route + ThermalAnalysis pairs.

    route_analyses:
        List of dictionaries containing:

        {
            "route": Route,
            "thermal": ThermalAnalysis
        }
    """

    if not route_analyses:
        return []

    preferences = get_preferences(
        vehicle=vehicle,
        priority=priority,
    )

    # --------------------------------------------------
    # Remove routes without thermal analysis
    # --------------------------------------------------

    valid = [
        item
        for item in route_analyses
        if item["thermal"].thermal_score is not None
    ]

    if not valid:
        return []

    # --------------------------------------------------
    # Time tolerance
    #
    # We deliberately do this here rather than using
    # the old dictionary-based function because our
    # new model is object-based.
    # --------------------------------------------------

    fastest_time = min(
        item["route"].duration_min
        for item in valid
    )

    if max_extra_minutes is not None:

        eligible = [
            item
            for item in valid
            if (
                item["route"].duration_min
                <= fastest_time
                + max_extra_minutes
            )
        ]

    else:

        eligible = valid

    if not eligible:
        return []

    # --------------------------------------------------
    # Metric ranges
    # --------------------------------------------------

    durations = [
        item["route"].duration_min
        for item in eligible
    ]

    distances = [
        item["route"].distance_m
        for item in eligible
    ]

    thermal_scores = [
        item["thermal"].thermal_score
        for item in eligible
    ]

    min_duration = min(durations)
    max_duration = max(durations)

    min_distance = min(distances)
    max_distance = max(distances)

    min_thermal = min(thermal_scores)
    max_thermal = max(thermal_scores)

    # --------------------------------------------------
    # Calculate scores
    # --------------------------------------------------

    scored = []

    for item in eligible:

        route = item["route"]
        thermal = item["thermal"]

        time_cost = normalize(
            route.duration_min,
            min_duration,
            max_duration,
        )

        distance_cost = normalize(
            route.distance_m,
            min_distance,
            max_distance,
        )

        thermal_cost = normalize(
            thermal.thermal_score,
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
            route.duration_min
            - fastest_time
        )

        scored_route = ScoredRoute(

            route=route,

            thermal=thermal,

            thermal_cost=thermal_cost,

            time_cost=time_cost,

            distance_cost=distance_cost,

            final_score=final_score,

            extra_time_minutes=extra_time,
        )

        scored.append(
            scored_route
        )

    # --------------------------------------------------
    # Rank
    # --------------------------------------------------

    scored.sort(
        key=lambda item:
            item.final_score
    )

    for rank, item in enumerate(
        scored,
        start=1,
    ):

        item.rank = rank

    return scored