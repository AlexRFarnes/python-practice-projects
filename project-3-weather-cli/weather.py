"""Pure weather parsing: JSON in, data out.

Nothing in this module talks to the network. `cli.py` fetches the Open-Meteo
responses and passes the decoded dicts here, the same split as Project 2's
`word_counter.py` / `wordfreq.py`.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Location:
    """A city resolved by the geocoding API."""

    name: str
    latitude: float
    longitude: float
    country: str


@dataclass(frozen=True)
class DailyForecast:
    """One day of the forecast. `date` is an ISO date string, `YYYY-MM-DD`."""

    date: str
    weather_code: int
    temp_min: float
    temp_max: float


@dataclass(frozen=True)
class Forecast:
    """Current conditions plus the daily rows that belong with them."""

    temperature: float
    weather_code: int
    wind_speed: float
    days: list[DailyForecast]


def parse_location(payload: dict) -> Location | None:
    """Build a `Location` from an Open-Meteo geocoding response.

    Use the first item in `results` (name, latitude, longitude, country).
    Return `None` when `results` is missing or empty — that is how the API
    reports that the city was not found.
    https://open-meteo.com/en/docs/geocoding-api
    """
    raise NotImplementedError


def parse_forecast(payload: dict) -> Forecast:
    """Build a `Forecast` from an Open-Meteo forecast response.

    Current temperature, weather code, and wind speed come from the `current`
    object. Daily rows come from the parallel arrays under `daily` (`time`,
    `weather_code`, `temperature_2m_min`, `temperature_2m_max`): index `i` of
    each array describes the same day.
    https://open-meteo.com/en/docs
    """
    raise NotImplementedError
