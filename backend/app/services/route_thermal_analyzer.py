from app.models.thermal import ThermalAnalysis

from app.services.route_thermal import (
    match_route_to_heatmap,
    calculate_distance_weighted_temperature,
    calculate_thermal_exposure_score,
)



def get_thermal_level(temperature):
    """
    Convert weighted temperature into a simple
    human-readable thermal level.

    These thresholds are presentation labels,
    not medical or safety classifications.
    """

    if temperature is None:
        return "unknown"

    if temperature < 25:
        return "cool"

    if temperature < 28:
        return "warm"

    if temperature < 31:
        return "hot"

    return "very_hot"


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

    thermal_level = get_thermal_level(
        weighted_temperature
    )

    if thermal_result is None:
        return ThermalAnalysis(
            weighted_temperature=weighted_temperature,
            thermal_score=None,
            thermal_level=None,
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
            thermal_result["weighted_temperature"]
        ),

        thermal_score=(
            thermal_result["score"]
        ),

        peak_temperature=(
            thermal_result["peak_temperature"]
        ),

        thermal_level=thermal_level,

        hot_distance_m=(
            thermal_result["hot_distance_m"]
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