import os
import time

import requests
from dotenv import load_dotenv


load_dotenv()


FORTYGUARD_API_KEY = os.getenv("FORTYGUARD_API_KEY")

FORTYGUARD_BASE_URL = "https://api.fortyguard.com"


def _get_headers():
    """
    Build authentication headers for FortyGuard.
    """

    if not FORTYGUARD_API_KEY:
        raise RuntimeError(
            "FORTYGUARD_API_KEY is missing from .env"
        )

    return {
        "api-key": FORTYGUARD_API_KEY,
        "Content-Type": "application/json",
    }


def create_heatmap(
    polygon_aoi,
    start_date,
    start_time,
    granularity=100,
):
    """
    Submit a FortyGuard temperature heatmap request.

    Returns:
        activity_id
    """

    url = (
        f"{FORTYGUARD_BASE_URL}"
        "/v1/heatmap"
    )

    payload = {
        "polygon_aoi": polygon_aoi,

        "date_time": {
            "start_date": start_date,
            "start_time": start_time,
            "filter_type": 1,
        },

        "granularity": granularity,
    }

    response = requests.post(
        url,
        headers=_get_headers(),
        json=payload,
        timeout=30,
    )

    if not response.ok:
        raise RuntimeError(
            "FortyGuard heatmap request failed "
            f"({response.status_code}): "
            f"{response.text}"
        )

    data = response.json()

    activity_id = (
        data
        .get("data", {})
        .get("activity_id")
    )

    if not activity_id:
        raise RuntimeError(
            "FortyGuard did not return "
            "an activity_id."
        )

    return activity_id


def get_activity_result(
    activity_id,
    max_attempts=60,
    poll_interval=2,
):
    """
    Poll FortyGuard until the heatmap task
    completes.

    Returns:
        FortyGuard result object containing
        map_data and stats_data.
    """

    url = (
        f"{FORTYGUARD_BASE_URL}"
        f"/v1/status/{activity_id}"
    )

    headers = _get_headers()

    for attempt in range(max_attempts):

        response = requests.get(
            url,
            headers=headers,
            timeout=30,
        )

        if not response.ok:
            raise RuntimeError(
                "FortyGuard status request failed "
                f"({response.status_code}): "
                f"{response.text}"
            )

        payload = response.json()

        data = payload.get(
            "data",
            {},
        )

        status = data.get(
            "status",
            ""
        ).lower()

        if status == "completed":
            result = data.get(
                "result"
            )

            if not result:
                raise RuntimeError(
                    "FortyGuard completed the task "
                    "but returned no result."
                )

            return result

        if status in {
            "failed",
            "error",
        }:
            raise RuntimeError(
                "FortyGuard heatmap processing "
                f"failed for activity "
                f"{activity_id}."
            )

        print(
            f"FortyGuard heatmap processing... "
            f"attempt {attempt + 1}/{max_attempts}"
        )

        time.sleep(
            poll_interval
        )

    raise TimeoutError(
        "FortyGuard heatmap did not complete "
        f"within {max_attempts * poll_interval} "
        "seconds."
    )


def generate_heatmap(
    polygon_aoi,
    start_date,
    start_time,
    granularity=100,
):
    """
    Submit and retrieve a FortyGuard heatmap.
    """

    activity_id = create_heatmap(
        polygon_aoi=polygon_aoi,
        start_date=start_date,
        start_time=start_time,
        granularity=granularity,
    )

    print(
        f"FortyGuard activity created: "
        f"{activity_id}"
    )

    result = get_activity_result(
        activity_id
    )

    print(
        "DEBUG: FortyGuard result received"
    )

    print(
        "DEBUG: result keys =",
        result.keys()
    )

    print(
        "DEBUG: map_data type =",
        result.get("map_data", {}).get("type")
    )

    print(
        "DEBUG: map_data feature count =",
        len(
            result.get(
                "map_data",
                {}
            ).get(
                "features",
                []
            )
        )
    )

    return result