from app.services.fortyguard import generate_heatmap


def get_heatmap_features(
    polygon_aoi,
    start_date,
    start_time,
    granularity=100,
):
    """
    Generate a FortyGuard heatmap and return
    its GeoJSON thermal features.
    """

    result = generate_heatmap(
        polygon_aoi=polygon_aoi,
        start_date=start_date,
        start_time=start_time,
        granularity=granularity,
    )

    map_data = result.get(
        "map_data",
        {}
    )

    features = map_data.get(
        "features",
        []
    )

    if not features:
        print("DEBUG: FortyGuard returned no thermal features.")
        print("DEBUG: map_data =", map_data)

        raise RuntimeError(
            "FortyGuard returned no thermal features."
    )

    return features