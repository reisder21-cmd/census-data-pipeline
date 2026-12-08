"""HTTP client for the Census API: one request, with timeouts and retries."""

import logging
import random
import time

import requests

from census_ingest.config import BASE_URL, Settings

logger = logging.getLogger(__name__)

TIMEOUT_SECONDS = (5, 30)  # (connect, read)
MAX_ATTEMPTS = 4
RETRYABLE_STATUS = {429, 500, 502, 503, 504}


class CensusAPIError(Exception):
    """Raised when the Census API call fails in a way retrying won't fix."""


def build_url(settings: Settings) -> str:
    """e.g. https://api.census.gov/data/2024/acs/acs5"""
    return f"{BASE_URL}/{settings.year}/{settings.dataset}"


def build_params(settings: Settings) -> dict[str, str]:
    """Query parameters: everything after the ? in the URL."""
    return {
        "get": ",".join(settings.variables),
        "for": settings.geography,
        "key": settings.api_key,
    }


def fetch(settings: Settings) -> list[list[str]]:
    """Call the API and return the raw rows (header first). Retries temporary failures."""
    url = build_url(settings)
    params = build_params(settings)

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = requests.get(url, params=params, timeout=TIMEOUT_SECONDS)

        except (requests.ConnectionError, requests.Timeout) as exc:
            # Network problem: worth retrying. Log only the error TYPE;
            # the full message can contain the URL, including the key.
            logger.warning(
                "Attempt %d/%d: network error (%s)", attempt, MAX_ATTEMPTS, type(exc).__name__
            )

        else:
            if response.status_code == 200:
                try:
                    return response.json()
                except ValueError:
                    raise CensusAPIError(
                        "Census API returned HTTP 200 but the body was not JSON "
                        "(often an invalid or missing API key)."
                    ) from None

            if response.status_code not in RETRYABLE_STATUS:
                raise CensusAPIError(
                    f"Census API returned HTTP {response.status_code} (not retryable): "
                    f"{response.text[:200]}"
                )

            logger.warning(
                "Attempt %d/%d: HTTP %d, will retry", attempt, MAX_ATTEMPTS, response.status_code
            )

        if attempt < MAX_ATTEMPTS:
            delay = 2**attempt + random.uniform(0, 1)  # noqa: S311  jitter only, not security-sensitive
            logger.info("Waiting %.1f seconds before retrying", delay)
            time.sleep(delay)

    raise CensusAPIError(f"Census API request failed after {MAX_ATTEMPTS} attempts")
