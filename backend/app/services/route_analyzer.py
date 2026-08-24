from app.services.route_thermal import (
    match_route_to_heatmap,
    calculate_distance_weighted_temperature,
    calculate_thermal_exposure_score,
)


def analyze_route(
    route,
    heatmap_features,
    route_id=None,
):
    """
    Analyze one routing-service route
    against the FortyGuard thermal grid.
    """

    properties = route.get(
        "properties",
        {},
    )

    summary = properties.get(
        "summary",
        {},
    )

    coordinates = (
        route["geometry"]["coordinates"]
    )

    distance_m = summary.get(
        "distance",
        0,
    )

    duration_s = summary.get(
        "duration",
        0,
    )

    # ---------------------------------------------
    # Match route to thermal cells
    # ---------------------------------------------

    matches = match_route_to_heatmap(
        coordinates,
        heatmap_features,
    )

    # ---------------------------------------------
    # Weighted temperature
    # ---------------------------------------------

    weighted_temperature = (
        calculate_distance_weighted_temperature(
            matches
        )
    )

    # ---------------------------------------------
    # Thermal exposure
    # ---------------------------------------------

    thermal = (
        calculate_thermal_exposure_score(
            matches,
            heatmap_features,
        )
    )

    # ---------------------------------------------
    # Coverage
    # ---------------------------------------------

    if thermal:

        analyzed_distance = thermal[
            "total_analyzed_distance_m"
        ]

        coverage_percent = (
            analyzed_distance
            / distance_m
            * 100
            if distance_m > 0
            else 0
        )

    else:

        analyzed_distance = 0

        coverage_percent = 0

    # ---------------------------------------------
    # Return normalized route object
    # ---------------------------------------------

    return {
        "route_id": route_id,

        "distance_m": distance_m,

        "duration_s": duration_s,

        "duration_min": duration_s / 60,

        "geometry_points": len(
            coordinates
        ),

        "thermal": {
            "weighted_temperature_c":
                weighted_temperature,

            "score":
                thermal["score"]
                if thermal
                else None,

            "peak_temperature_c":
                thermal["peak_temperature"]
                if thermal
                else None,

            "hot_exposure_m":
                thermal["hot_distance_m"]
                if thermal
                else None,

            "analyzed_distance_m":
                analyzed_distance,

            "coverage_percent":
                coverage_percent,
        },
    }