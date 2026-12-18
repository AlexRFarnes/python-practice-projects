"""Tests for the pure functions in `weather.py`.

These must not call the network. Build a small dict by hand and pass it in.
Worth covering:

- parse_location: one result becomes a Location with that name, latitude,
  longitude, and country. Missing `results`, or an empty list, returns None.
- parse_forecast: current fields land on Forecast, and each index of the
  `daily` arrays becomes one DailyForecast, in order. Include at least two
  days so a mix-up between the parallel arrays fails the test.
"""

from weather import DailyForecast, Forecast, Location, parse_forecast, parse_location


def test_parse_location_uses_first_result() -> None:
    """A payload with one result yields that place's name, coordinates, and country."""
    payload = {
        "results": [
            {
                "id": 3530597,
                "name": "Mexico City",
                "latitude": 19.42847,
                "longitude": -99.12766,
                "elevation": 2240.0,
                "feature_code": "PPLC",
                "country_code": "MX",
                "admin1_id": 3527646,
                "timezone": "America/Mexico_City",
                "population": 12294193,
                "country_id": 3996063,
                "country": "Mexico",
                "admin1": "Mexico City",
            }
        ],
        "generationtime_ms": 0.17917156,
    }

    assert parse_location(payload) == Location(
        "Mexico City",
        19.42847,
        -99.12766,
        "Mexico",
    )


def test_parse_location_missing_results() -> None:
    """A payload with no `results` key returns None."""
    payload = {}
    assert parse_location(payload) is None


def test_parse_location_empty_results() -> None:
    """A payload whose `results` list is empty returns None."""
    payload = {"results": []}
    assert parse_location(payload) is None


def test_parse_forecast_pairs_daily_arrays() -> None:
    """Current conditions and two daily rows keep each day's values together."""
    payload = {
        "current": {
            "temperature_2m": 20.0,
            "weather_code": 1000,
            "wind_speed_10m": 10.0,
        },
        "daily": {
            "time": ["2026-01-01", "2026-01-02"],
            "weather_code": [99, 96],
            "temperature_2m_min": [15.0, 10.0],
            "temperature_2m_max": [25.0, 20.0],
        },
    }

    assert parse_forecast(payload) == Forecast(
        20.0,
        1000,
        10.0,
        [
            DailyForecast("2026-01-01", 99, 15.0, 25.0),
            DailyForecast("2026-01-02", 96, 10.0, 20.0),
        ],
    )
