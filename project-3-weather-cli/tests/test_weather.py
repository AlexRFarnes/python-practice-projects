"""Tests for the pure functions in `weather.py`.

These must not call the network. Build a small dict by hand and pass it in.
Worth covering:

- parse_location: one result becomes a Location with that name, latitude,
  longitude, and country. Missing `results`, or an empty list, returns None.
- parse_forecast: current fields land on Forecast, and each index of the
  `daily` arrays becomes one DailyForecast, in order. Include at least two
  days so a mix-up between the parallel arrays fails the test.
"""

from weather import parse_forecast, parse_location


def test_parse_location_uses_first_result() -> None:
    """A payload with one result yields that place's name, coordinates, and country."""
    raise NotImplementedError


def test_parse_location_missing_results() -> None:
    """A payload with no `results` key returns None."""
    raise NotImplementedError


def test_parse_location_empty_results() -> None:
    """A payload whose `results` list is empty returns None."""
    raise NotImplementedError


def test_parse_forecast_pairs_daily_arrays() -> None:
    """Current conditions and two daily rows keep each day's values together."""
    raise NotImplementedError
