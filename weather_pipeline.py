"""Read, validate and store small CSV datasets; see notebook 12."""

import csv
import json
from datetime import datetime
from pathlib import Path

from weather_validation import parse_number, validate_number

FIELDS = [
    "station_id", "location", "timestamp", "temperature_c",
    "humidity_percent", "wind_speed_kmh",
]


def validate_station_id(station_id: str) -> str:
    """Keep leading zeros; require exactly three digits from 0 to 9."""
    station_id = station_id.strip()
    if len(station_id) != 3 or not station_id.isascii() or not station_id.isdigit():
        raise ValueError("Station ID must contain three ASCII digits.")
    return station_id


def validate_location(location: str) -> str:
    """Remove spaces at either end; reject an empty location."""
    location = location.strip()
    if not location:
        raise ValueError("Location is missing.")
    return location


def validate_timestamp(timestamp: str) -> str:
    """Require an existing date in the exact UTC format YYYY-MM-DDTHH:MM:SSZ."""
    timestamp = timestamp.strip()
    try:
        parsed = datetime.strptime(timestamp, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError as error:
        raise ValueError(f"Invalid UTC timestamp: {timestamp}") from error
    if parsed.strftime("%Y-%m-%dT%H:%M:%SZ") != timestamp:
        raise ValueError("Incorrect timestamp format.")
    return timestamp


def validate_record(row: dict) -> dict:
    """Return a new clean record, or raise at the first invalid field.

    DictReader represents missing columns as None and extra columns under
    a None key. Both cases are rejected before any values are converted.
    """
    if not isinstance(row, dict):
        raise TypeError("Record must be a dictionary.")
    if set(row) != set(FIELDS):
        raise ValueError("Unexpected record fields (possibly an extra CSV value).")
    for field in FIELDS:
        if not isinstance(row[field], str):
            raise ValueError(f"Missing or invalid field: {field}")
    return {
        "station_id": validate_station_id(row["station_id"]),
        "location": validate_location(row["location"]),
        "timestamp": validate_timestamp(row["timestamp"]),
        "temperature_c": validate_number(
            parse_number(row["temperature_c"], "Temperature"), -50, 60, "Temperature"
        ),
        "humidity_percent": validate_number(
            parse_number(row["humidity_percent"], "Humidity"), 0, 100, "Humidity"
        ),
        "wind_speed_kmh": validate_number(
            parse_number(row["wind_speed_kmh"], "Wind speed"), 0, 300, "Wind speed"
        ),
    }


def process_csv(
    filename: str | Path, encoding: str = "utf-8"
) -> tuple[list[dict], list[dict]]:
    """Check column names, then separate accepted and rejected rows.

    line_number identifies the last line of text read for a record.
    File, text-decoding and CSV-format errors stop this function and are left
    for the code that called it to handle. This function writes no output files.
    """
    accepted, rejected = [], []
    with open(filename, encoding=encoding, newline="") as file:
        reader = csv.DictReader(file, strict=True)
        headers = reader.fieldnames
        if (headers is None or len(headers) != len(FIELDS)
                or set(headers) != set(FIELDS)):
            raise ValueError("CSV file has unexpected column headings.")
        for row in reader:
            try:
                clean_record = validate_record(row)
            except (TypeError, ValueError) as error:
                rejected.append({
                    "line_number": reader.line_num,
                    "reason": str(error),
                    "original_record": row,
                })
            else:
                accepted.append(clean_record)
    return accepted, rejected


def save_accepted(filename: str | Path, records: list[dict]) -> None:
    """Replace a CSV export, including its header even if there are no records."""
    with open(filename, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)


def save_rejected(filename: str | Path, records: list[dict]) -> None:
    """Save rejected records and reasons in JSON, replacing any earlier file."""
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(records, file, indent=2, ensure_ascii=False, allow_nan=False)
