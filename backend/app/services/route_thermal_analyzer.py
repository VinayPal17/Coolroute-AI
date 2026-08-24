from app.models.thermal import ThermalAnalysis

from app.services.route_thermal import (
    match_route_to_heatmap,
    calculate_distance_weighted_temperature,
    calculate_thermal_exposure_score,
)


def analyze_route_thermal(
    route,
    heatmap_features,
):
    """
    Analyze thermal exposure for a CoolRoute Route.
    """

    coordinates = (
        route.geometry.get("coordinates", [])
    )

    if not coordinates:
        raise ValueError(
            f"Route {route.route_id} "
            "does not contain geometry coordinates."
        )

    matches = match_route_to_heatmap(
        coordinates,
        heatmap_features,
    )

    thermal_result = (
        calculate_thermal_exposure_score(
            matches,
            heatmap_features,
        )
    )

    weighted_temperature = (
        calculate_distance_weighted_temperature(
            matches
        )
    )

    if thermal_result is None:
        return ThermalAnalysis(
            weighted_temperature=weighted_temperature,
            thermal_score=None,
            peak_temperature=None,
            hot_distance_m=0.0,
            total_analyzed_distance_m=0.0,
            thermal_coverage_percent=0.0,
            matched_cells=0,
        )

    analyzed_distance = (
        thermal_result[
            "total_analyzed_distance_m"
        ]
    )

    route_distance = route.distance_m

    if route_distance > 0:
        coverage = (
            analyzed_distance
            / route_distance
            * 100
        )
    else:
        coverage = 0.0

    return ThermalAnalysis(
        weighted_temperature=(
            thermal_result[
                "weighted_temperature"
            ]
        ),

        thermal_score=(
            thermal_result["score"]
        ),

        peak_temperature=(
            thermal_result[
                "peak_temperature"
            ]
        ),

        hot_distance_m=(
            thermal_result[
                "hot_distance_m"
            ]
        ),

        total_analyzed_distance_m=(
            analyzed_distance
        ),

        thermal_coverage_percent=round(
            coverage,
            2,
        ),

        matched_cells=len(matches),
    )