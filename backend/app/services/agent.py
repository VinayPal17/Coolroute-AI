def run_route_agent(agent_context):
    """
    Make a high-level route decision from the structured
    CoolRoute agent context.

    This layer does NOT recalculate routing or thermal scores.
    It reasons over the results already produced by the backend.
    """

    if not agent_context:
        raise ValueError("Agent context is required.")

    user_preferences = agent_context.get(
        "user_preferences",
        {},
    )

    recommended = agent_context.get(
        "recommended_route",
        {},
    )

    candidate_routes = agent_context.get(
        "candidate_routes",
        [],
    )

    if not recommended:
        raise ValueError(
            "Recommended route information is missing."
        )

    if not candidate_routes:
        raise ValueError(
            "Candidate route information is missing."
        )

    vehicle = user_preferences.get(
        "vehicle",
        "walking",
    )

    priority = user_preferences.get(
        "priority",
        "balanced",
    )

    max_extra_minutes = user_preferences.get(
        "max_extra_minutes"
    )

    recommended_route_id = recommended.get(
        "route_id"
    )

    recommended_temperature = recommended.get(
        "weighted_temperature"
    )

    recommended_extra_time = recommended.get(
        "extra_time_minutes",
        0,
    )

    recommended_thermal_level = recommended.get(
        "thermal_level"
    )

    # --------------------------------------------------
    # Find fastest candidate route
    # --------------------------------------------------

    fastest_route = min(
        candidate_routes,
        key=lambda route: route.get(
            "duration_min",
            float("inf"),
        ),
    )

    fastest_route_id = fastest_route.get(
        "route_id"
    )

    fastest_temperature = fastest_route.get(
        "weighted_temperature"
    )

    fastest_duration = fastest_route.get(
        "duration_min",
        0,
    )

    recommended_duration = next(
        (
            route.get(
                "duration_min",
                0,
            )
            for route in candidate_routes
            if route.get("route_id")
            == recommended_route_id
        ),
        0,
    )

    # --------------------------------------------------
    # Temperature difference
    #
    # Positive = recommended route is cooler
    # --------------------------------------------------

    temperature_difference = 0.0

    if (
        recommended_temperature is not None
        and fastest_temperature is not None
    ):
        temperature_difference = (
            fastest_temperature
            - recommended_temperature
        )

    temperature_difference = round(
        temperature_difference,
        2,
    )

    # --------------------------------------------------
    # Extra travel time
    # --------------------------------------------------

    extra_time = (
        recommended_duration
        - fastest_duration
    )

    extra_time = max(
        0.0,
        extra_time,
    )

    extra_time = round(
        extra_time,
        2,
    )

    # --------------------------------------------------
    # Determine thermal significance
    # --------------------------------------------------

    if temperature_difference >= 1.0:

        thermal_category = "significantly_cooler"

    elif temperature_difference >= 0.5:

        thermal_category = "meaningfully_cooler"

    elif temperature_difference >= 0.05:

        thermal_category = "slightly_cooler"

    elif temperature_difference > 0:

        thermal_category = "marginal_thermal_benefit"

    else:

        thermal_category = "no_thermal_advantage"

    # --------------------------------------------------
    # Balanced priority
    # --------------------------------------------------

    if priority == "balanced":

        if recommended_route_id == fastest_route_id:

            decision = "balanced_best_option"

            reason = (
                f"{recommended_route_id} provides the best "
                "overall balance of thermal comfort and "
                "travel time."
            )

        elif temperature_difference >= 0.5:

            decision = "balanced_cooler_route"

            reason = (
                f"{recommended_route_id} is approximately "
                f"{temperature_difference:.2f}°C cooler than "
                "the fastest eligible route, with an acceptable "
                "travel-time tradeoff."
            )

        else:

            decision = "balanced_tradeoff"

            reason = (
                f"{recommended_route_id} provides a small "
                f"{temperature_difference:.2f}°C thermal advantage "
                "while maintaining a low travel-time increase."
            )        

    # --------------------------------------------------
    # Determine route decision
    # --------------------------------------------------

    if priority == "balanced":

        if recommended_route_id == fastest_route_id:

            decision = "balanced_best_option"

            reason = (
                f"{recommended_route_id} provides the best "
                "overall balance of thermal comfort and "
                "travel time."
            )

        elif temperature_difference >= 0.5:

            decision = "balanced_cooler_route"

            reason = (
                f"{recommended_route_id} is approximately "
                f"{temperature_difference:.2f}°C cooler than "
                "the fastest eligible route, with an acceptable "
                "travel-time tradeoff."
            )

        else:

            decision = "balanced_tradeoff"

            reason = (
                f"{recommended_route_id} provides a small "
                f"{temperature_difference:.2f}°C thermal advantage "
                "while maintaining a low travel-time increase."
            )

    elif recommended_route_id == fastest_route_id:

        decision = "fastest_route"

        if priority == "coolest":

            reason = (
                "The fastest eligible route also provides "
                "the best available route under the current "
                "thermal conditions."
            )

        elif priority == "fastest":

            reason = (
                "This route minimizes travel time while "
                "satisfying the current constraints."
            )

        else:

            reason = (
                "This route provides the best overall "
                "tradeoff for the current preferences."
            )

    else:

        if temperature_difference >= 0.5:

            decision = "marginal_thermal_benefit"

            reason = (
                f"{recommended_route_id} is "
                f"{temperature_difference:.2f}°C cooler "
                "than the fastest eligible route."
            )

        elif temperature_difference >= 0.05:

            decision = "cooler_route"

            reason = (
                f"{recommended_route_id} is "
                f"{temperature_difference:.2f}°C cooler "
                "than the fastest eligible route."
            )

        else:

            decision = "marginal_thermal_benefit"

            reason = (
                f"{recommended_route_id} provides only a "
                f"{temperature_difference:.2f}°C thermal "
                "advantage over the fastest eligible route."
            )

    # --------------------------------------------------
    # Reason
    # --------------------------------------------------

    if decision == "fastest_route":

        if priority == "fastest":

            reason = (
                "The fastest eligible route was selected "
                "because travel time is the user's priority."
            )

        elif recommended_route_id == fastest_route_id:

            reason = (
                "The fastest route also provides the best "
                "available option under the current thermal "
                "conditions."
            )

        else:

            reason = (
                "The fastest route is preferred for the "
                "current request."
            )

    elif decision == "significantly_cooler_route":

        reason = (
            f"{recommended_route_id} is approximately "
            f"{temperature_difference:.2f}°C cooler than "
            "the fastest eligible route."
        )

    elif decision == "cooler_route":

        reason = (
            f"{recommended_route_id} is approximately "
            f"{temperature_difference:.2f}°C cooler than "
            "the fastest eligible route."
        )

    elif decision == "slightly_cooler_route":

        reason = (
            f"{recommended_route_id} is approximately "
            f"{temperature_difference:.2f}°C cooler than "
            "the fastest eligible route."
        )

    elif decision == "marginal_thermal_benefit":

        reason = (
            f"{recommended_route_id} provides only a "
            f"{temperature_difference:.2f}°C thermal "
            "advantage over the fastest eligible route."
        )

    else:

        reason = (
            "The recommended route does not provide a "
            "meaningful thermal advantage over the fastest "
            "eligible route."
        )

    # --------------------------------------------------
    # Tradeoff
    # --------------------------------------------------

    if extra_time <= 0.01:

        tradeoff = "No additional travel time."

    else:

        tradeoff = (
            f"Adds approximately "
            f"{extra_time:.2f} minutes "
            "of travel time."
        )

    # --------------------------------------------------
    # Confidence
    # --------------------------------------------------

    absolute_temperature_difference = abs(
        temperature_difference
    )

    if decision == "fastest_route":

        confidence = 0.90

    elif absolute_temperature_difference >= 1.0:

        confidence = 0.95

    elif absolute_temperature_difference >= 0.5:

        confidence = 0.90

    elif absolute_temperature_difference >= 0.1:

        confidence = 0.80

    elif absolute_temperature_difference >= 0.05:

        confidence = 0.70

    elif absolute_temperature_difference > 0:

        confidence = 0.55

    else:

        confidence = 0.80

    # --------------------------------------------------
    # User-facing message
    # --------------------------------------------------

    if decision == "fastest_route":

        message = (
            f"{recommended_route_id} is recommended "
            "because it provides the best available "
            "option for the current request."
        )

    elif decision == "balanced_best_option":

        message = (
            f"{recommended_route_id} provides the best "
            "overall balance between thermal comfort "
            "and travel time."
        )

    elif decision == "balanced_cooler_route":

        message = (
            f"{recommended_route_id} is approximately "
            f"{abs(temperature_difference):.2f}°C cooler "
            "than the fastest eligible route while "
            "remaining within a reasonable travel-time tradeoff."
        )

    elif decision == "balanced_tradeoff":

        message = (
            f"{recommended_route_id} provides a small "
            f"{abs(temperature_difference):.2f}°C thermal "
            f"advantage for only {extra_time:.2f} additional "
            "minutes of travel."
        )

    elif decision == "marginal_thermal_benefit":

        message = (
            f"{recommended_route_id} is approximately "
            f"{abs(temperature_difference):.2f}°C cooler "
            "than the fastest eligible route, making "
            "the additional travel time worthwhile."
        )

    elif decision == "cooler_route":

        message = (
            f"{recommended_route_id} is approximately "
            f"{abs(temperature_difference):.2f}°C cooler "
            "than the fastest eligible route."
        )

    else:

        message = (
            f"{recommended_route_id} is only "
            f"{abs(temperature_difference):.2f}°C cooler "
            "than the fastest eligible route, so the "
            "thermal advantage is relatively small."
        )

    # --------------------------------------------------
    # Agent action
    # --------------------------------------------------

    if priority == "coolest":

        if decision in {
            "significantly_cooler_route",
            "cooler_route",
        }:

            action = (
                f"Recommend {recommended_route_id} "
                "because the thermal benefit justifies "
                "the additional travel time."
            )

        elif decision == "marginal_thermal_benefit":

            action = (
                f"Recommend {recommended_route_id}, "
                "but indicate that the thermal advantage "
                "is small."
            )

        else:

            action = (
                f"Recommend {recommended_route_id}."
            )

    elif priority == "balanced":

        action = (
            f"Recommend {recommended_route_id} as the "
            "best balance between thermal comfort and "
            "travel time."
        )

    elif priority == "fastest":

        action = (
            f"Prefer {fastest_route_id} because "
            "the user prioritized travel time."
        )

    else:

        action = (
            f"Recommend {recommended_route_id} "
            "based on the combined route score."
        )

    # --------------------------------------------------
    # Return agent decision
    # --------------------------------------------------

    return {
        "decision": decision,

        "confidence": confidence,

        "message": message,

        "reason": reason,

        "tradeoff": tradeoff,

        "action": action,

        "temperature_difference_c": (
            temperature_difference
        ),

        "extra_time_minutes": (
            round(
                recommended_extra_time,
                2,
            )
        ),

        "recommended_route_id": (
            recommended_route_id
        ),

        "thermal_level": (
            recommended_thermal_level
        ),

        "vehicle": vehicle,

        "priority": priority,

        "max_extra_minutes": (
            max_extra_minutes
        ),
    }