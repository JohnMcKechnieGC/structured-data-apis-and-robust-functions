"""Combine local observations and API model estimates; see notebook 15."""

import csv
import json
from pathlib import Path
from urllib.error import HTTPError, URLError

from robust_weather_api import extract_weather, fetch_weather
from weather_pipeline import process_csv, save_rejected

OUTPUT_FIELDS = [
    "source", "source_id", "data_kind", "retrieval_mode", "source_file",
    "location", "timestamp", "temperature_c", "humidity_percent", "wind_speed_kmh",
]


def ingest_sources(
    csv_path: str | Path,
    api_sample_path: str | Path,
    output_dir: str | Path,
    use_live_api: bool = False,
) -> dict:
    """Validate two sources and replace their combined exports.

    Record expected input problems with the rejected data. Leave unexpected
    programming errors and file-writing errors for the calling code to handle.
    Report a failed API request without replacing it with made-up sample data.
    Keep these small datasets in memory and write each output file separately.
    """
    csv_path, api_sample_path, output_dir = map(
        Path, (csv_path, api_sample_path, output_dir)
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    accepted, rejected = [], []

    # Extract, parse and validate local station observations.
    try:
        local, local_rejected = process_csv(csv_path)
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        rejected.append({
            "source": "local_csv", "source_file": csv_path.name,
            "stage": "read_source", "reason": str(error), "original_record": None,
        })
    else:
        for row in local:
            accepted.append({
                "source": "local_csv", "source_id": row["station_id"],
                "data_kind": "station observation", "retrieval_mode": "local file",
                "source_file": csv_path.name,
                # ** copies these fields into the new dictionary. station_id
                # is already stored under the shared column name source_id.
                **{key: value for key, value in row.items() if key != "station_id"},
            })
        for problem in local_rejected:
            rejected.append({
                "source": "local_csv", "source_file": csv_path.name,
                "stage": "validate_record", **problem,
            })

    # Retrieve once, preserve the response, then validate its meaning.
    raw_data = None
    api_stage = "retrieve_or_parse"
    api_source_file = "live request" if use_live_api else api_sample_path.name
    try:
        if use_live_api:
            raw_data = fetch_weather(54.9783, -1.6178)
        else:
            with api_sample_path.open(encoding="utf-8") as file:
                raw_data = json.load(file)
        api_stage = "validate_response"
        weather = extract_weather(raw_data)
    except (HTTPError, URLError, TimeoutError, OSError, UnicodeError,
            TypeError, ValueError) as error:
        rejected.append({
            "source": "Open-Meteo", "source_file": api_source_file,
            "stage": api_stage, "reason": str(error), "original_record": raw_data,
        })
    else:
        accepted.append({
            **weather, "source_id": "54.9783,-1.6178",
            "data_kind": "weather model estimate",
            "retrieval_mode": "live API" if use_live_api else "fictional sample",
            "source_file": api_source_file, "location": "Newcastle upon Tyne",
        })

    # Treat a repeated source, source ID and UTC time as a duplicate record.
    # Including the source prevents confusing model estimates with observations.
    unique, seen = [], set()
    for row in accepted:
        key = (row["source"], row["source_id"], row["timestamp"])
        if key in seen:
            rejected.append({
                "source": row["source"], "source_file": row["source_file"],
                "stage": "deduplicate", "reason": "Duplicate source/ID/timestamp.",
                "original_record": row,
            })
        else:
            seen.add(key)
            unique.append(row)
    accepted = unique

    # Store only after extraction and validation have completed.
    with (output_dir / "accepted.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(accepted)
    save_rejected(output_dir / "rejected.json", rejected)
    with (output_dir / "api_raw.json").open("w", encoding="utf-8") as file:
        # If the request failed, save null instead of leaving an old response here.
        json.dump(raw_data, file, indent=2, ensure_ascii=False)

    total = len(accepted) + len(rejected)
    summary = {
        "accepted": len(accepted), "rejected": len(rejected),
        "total_records_or_source_errors": total,
        "acceptance_percent": round(100 * len(accepted) / total, 2) if total else 0.0,
        "mean_temperature_c": (
            round(sum(row["temperature_c"] for row in accepted) / len(accepted), 2)
            if accepted else None
        ),
        "api_mode": "live API" if use_live_api else "fictional sample",
    }
    with (output_dir / "summary.json").open("w", encoding="utf-8") as file:
        json.dump(summary, file, indent=2, ensure_ascii=False, allow_nan=False)
    return summary
