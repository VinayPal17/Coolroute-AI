from dataclasses import dataclass
from typing import Any


@dataclass
class Route:
    """
    Internal CoolRoute representation of a route.
    """

    route_id: str

    vehicle: str

    distance_m: float

    duration_min: float

    geometry: Any

    raw: dict | None = None