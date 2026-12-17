"""CLI entry point: Typer command, HTTP calls, and Rich output.

Fetching JSON belongs here. Turning that JSON into `Location` / `Forecast`
belongs in `weather.py`.
"""

import typer
from weather import Forecast, Location

# Open-Meteo needs no API key. Geocoding turns a city name into coordinates;
# the forecast endpoint then takes those coordinates.
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def get_json(url: str, params: dict) -> dict:
    """GET `url` with `params` and return the decoded JSON object.

    Use `requests` with a timeout. Raise if the server responds with an HTTP
    error, and let network failures and timeouts propagate to the caller.
    https://requests.readthedocs.io/en/latest/user/quickstart/
    """
    raise NotImplementedError


def lookup_city(city: str) -> dict:
    """Call the geocoding endpoint for `city` and return the raw JSON body.

    Send the city as the `name` query parameter and cap how many matches come
    back. This returns the payload unchanged; `parse_location` interprets it.
    """
    raise NotImplementedError


def lookup_forecast(latitude: float, longitude: float, days: int) -> dict:
    """Call the forecast endpoint and return the raw JSON body.

    Request current temperature, weather code, and wind speed, plus `days`
    of daily weather code and min/max temperature. Pass `latitude` and
    `longitude` from the `Location` you already parsed.
    """
    raise NotImplementedError


def render(location: Location, forecast: Forecast) -> None:
    """Print `location` and `forecast` to the terminal with Rich.

    Show the place and the current conditions, then a table with one row per
    daily entry (date, conditions, low, high). `weather_code` is a WMO code;
    map it to a short label if you want the table to read as words.
    https://rich.readthedocs.io/en/stable/tables.html
    """
    raise NotImplementedError


def forecast(
    city: str = typer.Argument(help="City name to look up."),
    days: int = typer.Option(
        3, "--days", min=1, help="How many forecast days to show."
    ),
) -> None:
    """Print the current weather and a short daily forecast for `city`.

    Look up the city, parse a `Location`, and stop with a clear message when
    that returns `None`. Otherwise fetch the forecast, parse it, and render it.
    """
    raise NotImplementedError


def main() -> None:
    """Entry point (`uv run python weather_cli.py`)."""
    typer.run(forecast)


if __name__ == "__main__":
    main()
