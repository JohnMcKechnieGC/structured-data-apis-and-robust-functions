"""Retrieve and validate Open-Meteo current weather; see notebook 13."""

import json
from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import urlopen

from weather_validation import validate_number

BASE_URL = "https://api.open-meteo.com/v1/forecast"


def build_weather_url(latitude: float, longitude: float) -> str:
    """Validate coordinates before constructing a current-weather GET URL."""
    latitude = validate_number(latitude, -90, 90, "Latitude")
    longitude = validate_number(longitude, -180, 180, "Longitude")
    parameters = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
        "timezone": "GMT",
        "temperature_unit": "celsius",
        "wind_speed_unit": "kmh",
    }
    return BASE_URL + "?" + urlencode(parameters)


def fetch_weather(latitude: float, longitude: float) -> dict:
    """Request weather JSON; leave network errors for the calling code to handle.

    Return a Python dictionary. Check its measurements with extract_weather().
    The timeout limits a network wait, rather than the whole request's duration.
    """
    url = build_weather_url(latitude, longitude)
    with urlopen(url, timeout=10) as response:
        data = json.loads(response.read())
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object.")
    if data.get("error") is True:
        raise ValueError(str(data.get("reason", "API error")))
    return data


def extract_weather(data: dict) -> dict:
    """Check units, UTC time and measurements; return one weather record."""
    if not isinstance(data, dict):
        raise TypeError("Expected a dictionary.")
    if data.get("error") is True:
        raise ValueError(str(data.get("reason", "API error")))
    current = data.get("current")
    units = data.get("current_units")
    if not isinstance(current, dict):
        raise ValueError("Missing current weather object.")
    if not isinstance(units, dict):
        raise ValueError("Missing weather units.")
    expected_units = {
        "temperature_2m": "°C",
        "relative_humidity_2m": "%",
        "wind_speed_10m": "km/h",
    }
    for field, expected in expected_units.items():
        if units.get(field) != expected:
            raise ValueError(f"Unexpected unit for {field}.")
    offset = data.get("utc_offset_seconds")
    if isinstance(offset, bool) or not isinstance(offset, (int, float)) or offset != 0:
        raise ValueError("Expected a zero UTC offset.")
    time_text = current.get("time")
    if not isinstance(time_text, str):
        raise ValueError("Missing or invalid timestamp.")
    try:
        # Expect a date and time such as 2026-12-02T00:15, with no time-zone suffix.
        timestamp = datetime.strptime(time_text, "%Y-%m-%dT%H:%M")
    except ValueError as error:
        raise ValueError(f"Invalid API timestamp: {time_text!r}") from error
    if timestamp.strftime("%Y-%m-%dT%H:%M") != time_text:
        raise ValueError("Unexpected API timestamp format.")
    timestamp = timestamp.replace(tzinfo=timezone.utc)
    return {
        "timestamp": timestamp.isoformat().replace("+00:00", "Z"),
        "temperature_c": validate_number(
            current.get("temperature_2m"), -50, 60, "Temperature"
        ),
        "humidity_percent": validate_number(
            current.get("relative_humidity_2m"), 0, 100, "Humidity"
        ),
        "wind_speed_kmh": validate_number(
            current.get("wind_speed_10m"), 0, 300, "Wind speed"
        ),
        "source": "Open-Meteo",
    }
