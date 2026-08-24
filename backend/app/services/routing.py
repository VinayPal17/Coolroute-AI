import os

import requests
from dotenv import load_dotenv


load_dotenv()


ORS_API_KEY = os.getenv("ORS_API_KEY")

ORS_BASE_URL = "https://api.openrouteservice.org/v2/directions"


PROFILE_MAP = {
    "walking": "foot-walking",
    "bicycle": "cycling-regular",
    "car": "driving-car",
    "truck": "driving-hgv",
}


def get_route(
    start,
    end,
    vehicle="walking",
    alternatives=False,
):
    """
    Get a route from OpenRouteService.

    start:
        [longitude, latitude]

    end:
        [longitude, latitude]

    vehicle:
        walking | bicycle | car | truck

    alternatives:
        Whether to request alternative routes.
    """

    if not ORS_API_KEY:
        raise RuntimeError(
            "ORS_API_KEY is missing from .env"
        )

    if vehicle not in PROFILE_MAP:
        raise ValueError(
            f"Unsupported vehicle: {vehicle}"
        )

    profile = PROFILE_MAP[vehicle]

    url = f"{ORS_BASE_URL}/{profile}/geojson"

    headers = {
        "Authorization": ORS_API_KEY,
        "Content-Type": "application/json",
    }

    payload = {
        "coordinates": [
            start,
            end,
        ],
        "instructions": False,
        "geometry": True,
    }

    if alternatives:
        payload["alternative_routes"] = {
            "target_count": 3,
            "weight_factor": 1.6,
            "share_factor": 0.6,
        }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=30,
    )

    if not response.ok:

        raise RuntimeError(
            f"ORS routing failed "
            f"({response.status_code}): "
            f"{response.text}"
        )

    return response.json()