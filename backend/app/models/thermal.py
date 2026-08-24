from dataclasses import dataclass


@dataclass
class ThermalAnalysis:
    weighted_temperature: float | None
    thermal_score: float | None
    peak_temperature: float | None
    hot_distance_m: float
    total_analyzed_distance_m: float
    thermal_coverage_percent: float
    matched_cells: int