def build_recommendation(
    recommended,
    scored_routes,
):
    """
    Generate a human-readable recommendation
    from the scored route results.
    """

    if not recommended:
        raise ValueError(
            "A recommended route is required."
        )

    if not scored_routes:
        raise ValueError(
            "Scored routes are required."
        )

    recommended_route = recommended.route
    recommended_thermal = recommended.thermal

    # ---------------------------------------------
    # Find the fastest eligible route
    # ---------------------------------------------

    fastest = min(
        scored_routes,
        key=lambda item: item.route.duration_min,
    )

    fastest_route = fastest.route
    fastest_thermal = fastest.thermal

    # ---------------------------------------------
    # Calculate differences
    # ---------------------------------------------

    temperature_difference = (
        fastest_thermal.weighted_temperature
        - recommended_thermal.weighted_temperature
    )

    extra_time = (
        recommended_route.duration_min
        - fastest_route.duration_min
    )

    # Avoid negative zero / floating-point noise
    if abs(temperature_difference) < 0.005:
        temperature_difference = 0.0

    if abs(extra_time) < 0.005:
        extra_time = 0.0

    # ---------------------------------------------
    # Determine decision
    # ---------------------------------------------

    if recommended_route.route_id == fastest_route.route_id:

        decision = "fastest_route"

        if temperature_difference > 0.05:
            reason = (
                "The fastest eligible route also provides "
                "the best overall thermal tradeoff."
            )

        else:
            reason = (
                "The fastest eligible route is thermally "
                "similar to the alternatives."
            )

    else:

        if temperature_difference >= 0.5:

            decision = "significantly_cooler_route"

            reason = (
                f"{recommended_route.route_id.replace('_', ' ').title()} is "
                f"{temperature_difference:.2f}°C cooler than "
                "the fastest eligible route."
            )

        elif temperature_difference >= 0.05:

            decision = "cooler_route"

            reason = (
                f"{recommended_route.route_id.replace('_', ' ').title()} is "
                f"{temperature_difference:.2f}°C cooler than "
                "the fastest eligible route."
            )

        else:

            decision = "slightly_cooler_route"

            reason = (
                f"Route {recommended_route.route_id.replace('_', ' ').title()} is only "
                f"{temperature_difference:.2f}°C cooler than "
                "the fastest eligible route."
            )

    # ---------------------------------------------
    # Tradeoff
    # ---------------------------------------------

    if extra_time <= 0.01:

        tradeoff = (
            "No additional travel time."
        )

    elif extra_time < 1:

        tradeoff = (
            f"Adds only {extra_time:.2f} minutes "
            "of travel time."
        )

    else:

        tradeoff = (
            f"Adds {extra_time:.2f} minutes "
            "of travel time."
        )

    # ---------------------------------------------
    # Confidence
    # ---------------------------------------------

    absolute_temperature_difference = abs(
        temperature_difference
    )

    if absolute_temperature_difference >= 1.0:
        confidence = 0.95

    elif absolute_temperature_difference >= 0.5:
        confidence = 0.90

    elif absolute_temperature_difference >= 0.1:
        confidence = 0.80

    elif absolute_temperature_difference >= 0.05:
        confidence = 0.70

    else:
        confidence = 0.55

    # ---------------------------------------------
    # User-facing message
    # ---------------------------------------------

    if decision == "fastest_route":

        message = (
            f"Route {recommended_route.route_id.replace('_', ' ').title()} is "
            "recommended because it provides the best "
            "overall balance for the current request."
        )

    else:

        message = (
            f"Route {recommended_route.route_id.replace('_', ' ').title()} is "
            f"approximately "
            f"{abs(temperature_difference):.2f}°C cooler "
            f"than the fastest eligible route, while "
            f"adding only {max(extra_time, 0):.2f} minutes."
        )

    return {
        "decision": decision,
        "confidence": confidence,
        "message": message,
        "reason": reason,
        "tradeoff": tradeoff,
        "extra_time_minutes": round(
            max(extra_time, 0),
            2,
        ),
        "temperature_difference_c": round(
            temperature_difference,
            2,
        ),
    }