def interpret_user_intent(
    vehicle="walking",
    priority="balanced",
    max_extra_minutes=None,
    user_message=None,
):
    """
    Interpret optional natural-language user preferences.

    This is intentionally deterministic and safe.
    It does not modify route or thermal calculations.
    """

    vehicle = (vehicle or "walking").lower().strip()
    priority = (priority or "balanced").lower().strip()

    if user_message:
        message = user_message.lower()

        # Vehicle
        if any(word in message for word in ["walk", "walking", "pedestrian"]):
            vehicle = "walking"

        elif any(word in message for word in ["bike", "bicycle", "cycling"]):
            vehicle = "bicycle"

        elif any(word in message for word in ["motorcycle", "motorbike"]):
            vehicle = "motorcycle"

        elif "truck" in message:
            vehicle = "truck"

        elif any(word in message for word in ["car", "drive", "driving"]):
            vehicle = "car"

        # Priority
        if any(
            word in message
            for word in [
                "coolest",
                "cooler",
                "cool",
                "avoid heat",
                "less heat",
                "thermal comfort",
            ]
        ):
            priority = "coolest"

        elif any(
            word in message
            for word in [
                "fastest",
                "quickest",
                "quick",
                "least time",
            ]
        ):
            priority = "fastest"

        elif any(
            word in message
            for word in [
                "balanced",
                "best overall",
                "tradeoff",
            ]
        ):
            priority = "balanced"

        # Extra-time preference
        if max_extra_minutes is None:

            import re

            match = re.search(
                r"(\d+(?:\.\d+)?)\s*(?:minute|minutes|min)\s*(?:longer|extra|more)",
                message,
            )

            if match:
                max_extra_minutes = float(
                    match.group(1)
                )

    return {
        "vehicle": vehicle,
        "priority": priority,
        "max_extra_minutes": max_extra_minutes,
    }