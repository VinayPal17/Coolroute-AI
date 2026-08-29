def build_agent_context(
    scored_routes,
    recommended_route,
    vehicle,
    priority,
    max_extra_minutes,
    departure,
):
    """
    Build structured context for the CoolRoute
    decision agent.

    This does not make an AI/LLM call.
    It prepares reliable route information
    for the agent.
    """

    routes = []

    for item in scored_routes:

        routes.append({
            "route_id": item.route.route_id,

            "distance_m": round(
                item.route.distance_m,
                2,
            ),

            "duration_min": round(
                item.route.duration_min,
                2,
            ),

            "weighted_temperature": (
                item.thermal.weighted_temperature
            ),

            "thermal_score": (
                item.thermal.thermal_score
            ),

            "thermal_level":item.thermal.thermal_level,


            "peak_temperature": (
                item.thermal.peak_temperature
            ),

            "hot_distance_m": (
                item.thermal.hot_distance_m
            ),

            "thermal_coverage_percent": (
                item.thermal.thermal_coverage_percent
            ),

            "extra_time_minutes": round(
                item.extra_time_minutes,
                2,
            ),

            "final_score": round(
                item.final_score,
                2,
            ),

            "rank": item.rank,
        })

    return {
        "user_preferences": {
            "vehicle": vehicle,
            "priority": priority,
            "max_extra_minutes": (
                max_extra_minutes
            ),
            "departure": departure.isoformat(),
        },

        "recommended_route": {
            "route_id": (
                recommended_route.route.route_id
            ),

            "final_score": round(
                recommended_route.final_score,
                2,
            ),

            "thermal_score": (
                recommended_route.thermal.thermal_score
            ),

            "weighted_temperature": (
                recommended_route.thermal
                .weighted_temperature
            ),

            "thermal_level": (
                recommended_route.thermal.thermal_level
            ),

            "extra_time_minutes": round(
                recommended_route.extra_time_minutes,
                2,
            ),
        },

        "candidate_routes": routes,
    }