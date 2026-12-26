"""CLI entry point: Typer command, HTTP calls, and Rich output.

Fetching JSON belongs here. Turning that JSON into `Location` / `Forecast`
belongs in `weather.py`.
"""

import requests
import typer
from rich.console import Console
from rich.table import Table
from weather import Forecast, Location, parse_forecast, parse_location

# Open-Meteo needs no API key. Geocoding turns a city name into coordinates;
# the forecast endpoint then takes those coordinates.
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
WEATHER_CODE_TO_DESCRIPTION = {
    "0": "Clear sky",
    "1": "Mainly clear",
    "2": "Partly cloudy",
    "3": "Overcast",
    "45": "Fog",
    "48": "Depositing rime fog",
    "51": "Light drizzle",
    "53": "Moderate drizzle",
    "55": "Dense drizzle",
    "56": "Light freezing drizzle",
    "57": "Dense freezing drizzle",
    "61": "Slight rain",
    "63": "Moderate rain",
    "65": "Heavy rain",
    "66": "Light freezing rain",
    "67": "Heavy freezing rain",
    "71": "Slight snowfall",
    "73": "Moderate snowfall",
    "75": "Heavy snowfall",
    "77": "Snow grains",
    "80": "Slight rain showers",
    "81": "Moderate rain showers",
    "82": "Violent rain showers",
    "85": "Slight snow showers",
    "86": "Heavy snow showers",
    "95": "Thunderstorm",
    "96": "Thunderstorm with slight hail",
    "97": "Heavy thunderstorm",
    "99": "Thunderstorm with heavy hail",
}


def get_json(url: str, params: dict) -> dict:
    """GET `url` with `params` and return the decoded JSON object.

    Use `requests` with a timeout. Raise if the server responds with an HTTP
    error, and let network failures and timeouts propagate to the caller.
    https://requests.readthedocs.io/en/latest/user/quickstart/
    """
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def lookup_city(city: str) -> dict:
    """Call the geocoding endpoint for `city` and return the raw JSON body.

    Send the city as the `name` query parameter and cap how many matches come
    back. This returns the payload unchanged; `parse_location` interprets it.
    """
    return get_json(GEOCODING_URL, {"name": city, "count": 1})


def lookup_forecast(latitude: float, longitude: float, days: int) -> dict:
    """Call the forecast endpoint and return the raw JSON body.

    Request current temperature, weather code, and wind speed, plus `days`
    of daily weather code and min/max temperature. Pass `latitude` and
    `longitude` from the `Location` you already parsed.
    """
    return get_json(
        FORECAST_URL,
        {
            "latitude": latitude,
            "longitude": longitude,
            "current": ["temperature_2m", "weather_code", "wind_speed_10m"],
            "daily": ["weather_code", "temperature_2m_max", "temperature_2m_min"],
            "forecast_days": days,
        },
    )


def render(location: Location, forecast: Forecast) -> None:
    """Print `location` and `forecast` to the terminal with Rich.

    Show the place and the current conditions, then a table with one row per
    daily entry (date, conditions, low, high). `weather_code` is a WMO code;
    map it to a short label if you want the table to read as words.
    https://rich.readthedocs.io/en/stable/tables.html
    """
    console = Console()

    console.print(f"{location.name}, {location.country}")
    console.print(f"Current temperature: {forecast.temperature}°C")
    console.print(f"Current wind speed: {forecast.wind_speed} km/h")
    console.print(
        f"Current weather: {WEATHER_CODE_TO_DESCRIPTION.get(str(forecast.weather_code), 'Unknown weather code')}"
    )
    table = Table(show_header=True, header_style="bold")
    table.add_column("Date")
    table.add_column("Conditions")
    table.add_column("Low")
    table.add_column("High")
    for day in forecast.days:
        table.add_row(
            day.date,
            WEATHER_CODE_TO_DESCRIPTION.get(
                str(day.weather_code), "Unknown weather code"
            ),
            f"{day.temp_min}°C",
            f"{day.temp_max}°C",
        )

    console.print(table)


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
    try:
        payload = lookup_city(city)
        location = parse_location(payload)
        if location is None:
            typer.echo(f"City {city} not found")
            return

        payload = lookup_forecast(location.latitude, location.longitude, days)
        forecast = parse_forecast(payload)
        render(location, forecast)
    except requests.exceptions.RequestException as e:
        typer.echo(f"Error: {e}")


def main() -> None:
    """Entry point (`uv run python weather_cli.py`)."""
    typer.run(forecast)


if __name__ == "__main__":
    main()
