from shapely.geometry import LineString, shape
from shapely.ops import transform
from pyproj import Transformer


# WGS84 longitude/latitude → UTM Zone 18N
_TO_METERS = Transformer.from_crs(
    "EPSG:4326",
    "EPSG:32618",
    always_xy=True,
)

# UTM Zone 18N → WGS84
_TO_WGS84 = Transformer.from_crs(
    "EPSG:32618",
    "EPSG:4326",
    always_xy=True,
)


def match_route_to_heatmap(route_coordinates, heatmap_features):
    """
    Match a route against FortyGuard thermal polygons.

    Returns the thermal cells intersected by the route,
    including intersection distance in meters.
    """

    route_wgs84 = LineString(route_coordinates)

    # Project route into meters.
    route_meters = transform(
        _TO_METERS.transform,
        route_wgs84,
    )

    matches = []

    for feature in heatmap_features:

        geometry_wgs84 = shape(feature["geometry"])

        # Project thermal polygon into meters.
        geometry_meters = transform(
            _TO_METERS.transform,
            geometry_wgs84,
        )

        if route_meters.intersects(geometry_meters):

            intersection = route_meters.intersection(
                geometry_meters
            )

            if not intersection.is_empty:

                properties = feature.get(
                    "properties",
                    {}
                )

                matches.append({
                    "tile_id": properties.get("tile_id"),

                    "average_temperature": properties.get(
                        "average_temperature"
                    ),

                    "min_temperature": properties.get(
                        "min_temperature"
                    ),

                    "max_temperature": properties.get(
                        "max_temperature"
                    ),

                    "intersection_distance_m": (
                        intersection.length
                    ),
                })

    return matches

def calculate_distance_weighted_temperature(matches):
    """
    Calculate the route's distance-weighted
    average temperature.
    """

    valid_matches = [
        match
        for match in matches
        if match["average_temperature"] is not None
        and match["intersection_distance_m"] > 0
    ]

    if not valid_matches:
        return None

    total_distance = sum(
        match["intersection_distance_m"]
        for match in valid_matches
    )

    weighted_temperature = sum(
        match["average_temperature"]
        * match["intersection_distance_m"]
        for match in valid_matches
    )

    return weighted_temperature / total_distance

def calculate_thermal_exposure_score(
    matches,
    heatmap_features,
):
    """
    Calculate a relative 0-100 thermal exposure score.

    Higher score = relatively hotter route.
    This is a route-comparison metric, not a medical risk score.
    """

    if not matches:
        return None

    temperatures = [
        feature["properties"]["average_temperature"]
        for feature in heatmap_features
        if feature.get("properties", {}).get(
            "average_temperature"
        ) is not None
    ]

    if not temperatures:
        return None

    area_min = min(temperatures)
    area_max = max(temperatures)

    temperature_range = area_max - area_min

    if temperature_range == 0:
        intensity_score = 0.0
    else:
        weighted_temperature = (
            calculate_distance_weighted_temperature(matches)
        )

        intensity_score = (
            (weighted_temperature - area_min)
            / temperature_range
        ) * 100

    total_route_distance = sum(
        match["intersection_distance_m"]
        for match in matches
    )

    if total_route_distance <= 0:
        return None

    peak_temperature = max(
        match["max_temperature"]
        for match in matches
        if match["max_temperature"] is not None
    )

    peak_score = (
        (peak_temperature - area_min)
        / temperature_range
        * 100
        if temperature_range > 0
        else 0
    )

    # Define "hot" relative to the upper third
    hot_threshold = area_min + (
        temperature_range * 0.66
    )

    hot_distance = sum(
        match["intersection_distance_m"]
        for match in matches
        if match["average_temperature"] >= hot_threshold
    )

    hot_exposure_score = (
        hot_distance / total_route_distance
    ) * 100

    final_score = (
        0.50 * intensity_score
        + 0.30 * hot_exposure_score
        + 0.20 * peak_score
    )

    return {
        "score": round(final_score, 2),
        "intensity_score": round(
            intensity_score,
            2
        ),
        "hot_exposure_score": round(
            hot_exposure_score,
            2
        ),
        "peak_score": round(
            peak_score,
            2
        ),
        "weighted_temperature": round(
            calculate_distance_weighted_temperature(matches),
            2
        ),
        "peak_temperature": round(
            peak_temperature,
            2
        ),
        "hot_distance_m": round(
            hot_distance,
            2
        ),
        "total_analyzed_distance_m": round(
            total_route_distance,
            2
        ),
    }        