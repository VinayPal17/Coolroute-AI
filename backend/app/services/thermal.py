from dataclasses import dataclass


@dataclass
class MobilityProfile:
    name: str
    thermal_weight: float
    time_weight: float
    distance_weight: float
    shade_weight: float


MOBILITY_PROFILES = {

    "walking": MobilityProfile(
        name="Walking",
        thermal_weight=0.50,
        time_weight=0.25,
        distance_weight=0.05,
        shade_weight=0.20,
    ),

    "bicycle": MobilityProfile(
        name="Bicycle",
        thermal_weight=0.35,
        time_weight=0.35,
        distance_weight=0.15,
        shade_weight=0.15,
    ),

    "motorcycle": MobilityProfile(
        name="Motorcycle",
        thermal_weight=0.20,
        time_weight=0.50,
        distance_weight=0.20,
        shade_weight=0.10,
    ),

    "car": MobilityProfile(
        name="Car",
        thermal_weight=0.10,
        time_weight=0.60,
        distance_weight=0.30,
        shade_weight=0.00,
    ),

    "truck": MobilityProfile(
        name="Truck",
        thermal_weight=0.15,
        time_weight=0.55,
        distance_weight=0.30,
        shade_weight=0.00,
    ),
}

def calculate_temperature_statistics(heatmap_features):
    """
    Calculate basic statistics from FortyGuard thermal cells.
    """

    temperatures = [
        feature["properties"]["average_temperature"]
        for feature in heatmap_features
        if "average_temperature" in feature.get("properties", {})
    ]

    if not temperatures:
        raise ValueError("No temperature data found in heatmap.")

    return {
        "minimum": min(temperatures),
        "maximum": max(temperatures),
        "mean": sum(temperatures) / len(temperatures),
        "cell_count": len(temperatures),
    }