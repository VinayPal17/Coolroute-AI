from dataclasses import dataclass

from app.models.route import Route
from app.models.thermal import ThermalAnalysis


@dataclass
class ScoredRoute:

    route: Route

    thermal: ThermalAnalysis

    thermal_cost: float

    time_cost: float

    distance_cost: float

    final_score: float

    extra_time_minutes: float

    rank: int | None = None