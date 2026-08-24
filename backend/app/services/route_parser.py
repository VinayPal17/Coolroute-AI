from app.models.route import Route


def parse_routes(
    ors_response,
    vehicle,
):
    """
    Convert ORS GeoJSON into CoolRoute Route objects.
    """

    features = ors_response.get(
        "features",
        [],
    )

    routes = []

    for index, feature in enumerate(
        features,
        start=1,
    ):

        properties = feature.get(
            "properties",
            {},
        )

        summary = properties.get(
            "summary",
            {},
        )

        distance_m = float(
            summary.get(
                "distance",
                0,
            )
        )

        duration_seconds = float(
            summary.get(
                "duration",
                0,
            )
        )

        geometry = feature.get(
            "geometry",
            {},
        )

        route = Route(
            route_id=f"route_{index}",

            vehicle=vehicle,

            distance_m=distance_m,

            duration_min=(
                duration_seconds / 60
            ),

            geometry=geometry,

            raw=feature,
        )

        routes.append(route)

    return routes