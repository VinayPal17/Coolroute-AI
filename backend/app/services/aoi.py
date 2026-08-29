from typing import Iterable


def build_route_aoi(
    route_geometries: Iterable[dict],
    padding_degrees: float = 0.002,
):
    """
    Build a GeoJSON Polygon AOI around all candidate routes.

    route_geometries:
        Iterable of GeoJSON geometry dictionaries.

    padding_degrees:
        Extra longitude/latitude padding around the
        combined route bounding box.

    Returns:
        GeoJSON Polygon geometry.
    """

    coordinates = []

    for geometry in route_geometries:

        if not geometry:
            continue

        geometry_type = geometry.get(
            "type"
        )

        geometry_coordinates = geometry.get(
            "coordinates",
            []
        )

        if geometry_type == "LineString":

            coordinates.extend(
                geometry_coordinates
            )

        elif geometry_type == "MultiLineString":

            for line in geometry_coordinates:
                coordinates.extend(line)

    if not coordinates:
        raise ValueError(
            "No route geometry coordinates "
            "were provided."
        )

    longitudes = [
        point[0]
        for point in coordinates
    ]

    latitudes = [
        point[1]
        for point in coordinates
    ]

    min_lon = min(longitudes)
    max_lon = max(longitudes)

    min_lat = min(latitudes)
    max_lat = max(latitudes)

    min_lon -= padding_degrees
    max_lon += padding_degrees

    min_lat -= padding_degrees
    max_lat += padding_degrees

    polygon = [
        [
            min_lon,
            min_lat,
        ],
        [
            max_lon,
            min_lat,
        ],
        [
            max_lon,
            max_lat,
        ],
        [
            min_lon,
            max_lat,
        ],
        [
            min_lon,
            min_lat,
        ],
    ]

    return {
        "type": "Polygon",
        "coordinates": [
            polygon
        ],
    }