"""Automated checks of the weather examples; run these from notebook 14.

Each test_ method checks one behaviour. assertEqual checks a result;
assertRaises checks that invalid input causes the expected error.
subTest repeats a check for several inputs and labels any failure.
patch replaces a network function with a chosen response or error, so these
tests need no internet connection. TemporaryDirectory removes test files
automatically when its with block ends.
"""

import csv
import json
import unittest
from copy import deepcopy
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from ingestion_pipeline import ingest_sources
from robust_weather_api import build_weather_url, extract_weather, fetch_weather
from weather_pipeline import FIELDS, process_csv, validate_record, validate_timestamp
from weather_validation import parse_number, validate_number

INPUT = Path(__file__).resolve().parent / "data" / "input"


class TestNumericalValidation(unittest.TestCase):
    def test_inclusive_boundaries(self):
        for value in (0, 78, 100):
            with self.subTest(value=value):
                self.assertEqual(validate_number(value, 0, 100, "Humidity"), float(value))

    def test_out_of_range(self):
        for value in (-1, 101):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_number(value, 0, 100, "Humidity")

    def test_wrong_types(self):
        for value in (True, False, None, "78", []):
            with self.subTest(value=value), self.assertRaises(TypeError):
                validate_number(value, 0, 100, "Humidity")

    def test_nonfinite_numbers(self):
        for value in (float("nan"), float("inf"), -float("inf")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_number(value, 0, 100, "Humidity")

    def test_reversed_range(self):
        with self.assertRaises(ValueError):
            validate_number(5, 10, 0, "Value")

    def test_conversion(self):
        self.assertEqual(parse_number(" 12.5 ", "Temperature"), 12.5)

    def test_bad_text(self):
        for value in ("", "   ", "unknown"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_number(value, "Temperature")

    def test_wrong_conversion_type(self):
        with self.assertRaises(TypeError):
            parse_number(None, "Temperature")


class TestCSVValidation(unittest.TestCase):
    def test_clean_file_and_identifiers(self):
        accepted, rejected = process_csv(INPUT / "weather_readings.csv")
        self.assertEqual((len(accepted), len(rejected)), (8, 0))
        self.assertEqual(accepted[0]["station_id"], "001")
        self.assertEqual(accepted[6]["location"], "Newcastle, Quayside")
        self.assertEqual(accepted[7]["location"], "Café Weather Station")

    def test_dirty_file_and_original_value(self):
        accepted, rejected = process_csv(INPUT / "weather_readings_dirty.csv")
        self.assertEqual((len(accepted), len(rejected)), (3, 6))
        self.assertEqual(rejected[0]["line_number"], 4)
        self.assertEqual(rejected[0]["original_record"]["humidity_percent"], "145")

    def test_extended_file(self):
        accepted, rejected = process_csv(INPUT / "weather_readings_extended.csv")
        self.assertEqual((len(accepted), len(rejected)), (5, 11))
        self.assertAlmostEqual(sum(r["temperature_c"] for r in accepted) / 5, 13.66)

    def test_impossible_or_wrong_format_dates(self):
        for text in ("2026-02-30T09:00:00Z", "2026-10-15", "2026-10-15T09:00:00+01:00"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                validate_timestamp(text)

    def test_validation_does_not_mutate_row(self):
        with (INPUT / "weather_readings.csv").open(encoding="utf-8", newline="") as file:
            row = next(csv.DictReader(file))
        original = row.copy()
        cleaned = validate_record(row)
        self.assertEqual(row, original)
        self.assertIsInstance(cleaned["temperature_c"], float)

    def test_bad_duplicate_and_missing_headers(self):
        headers = ["station_id,wrong", ",".join(FIELDS[:-1]), ",".join(FIELDS[:-1] + [FIELDS[0]]), ""]
        with TemporaryDirectory() as folder:
            path = Path(folder) / "bad.csv"
            for header in headers:
                path.write_text(header + "\n", encoding="utf-8")
                with self.subTest(header=header), self.assertRaises(ValueError):
                    process_csv(path)

    def test_header_only_is_valid_empty_dataset(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "empty.csv"
            path.write_text(",".join(FIELDS) + "\n", encoding="utf-8")
            self.assertEqual(process_csv(path), ([], []))

    def test_invalid_csv_syntax(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "broken.csv"
            path.write_text(",".join(FIELDS) + '\n001,"unclosed quote', encoding="utf-8")
            with self.assertRaises(csv.Error):
                process_csv(path)

    def test_wrong_encoding(self):
        with self.assertRaises(UnicodeDecodeError):
            process_csv(INPUT / "encodings" / "legacy_cp1252.txt")


class TestWeatherAPI(unittest.TestCase):
    def setUp(self):
        self.sample = json.loads((INPUT / "sample_api_response.json").read_text(encoding="utf-8"))

    def test_valid_sample(self):
        result = extract_weather(self.sample)
        self.assertEqual(result["timestamp"], "2026-12-02T00:15:00Z")
        self.assertEqual(result["temperature_c"], 10.0)

    def test_invalid_values_and_units(self):
        cases = [
            ("current", "temperature_2m", None),
            ("current", "temperature_2m", True),
            ("current", "temperature_2m", "10.0"),
            ("current", "relative_humidity_2m", 150),
            ("current", "wind_speed_10m", -1),
            ("current_units", "temperature_2m", "°F"),
            ("current", "time", "2026-02-30T09:00"),
        ]
        for section, key, value in cases:
            changed = deepcopy(self.sample)
            changed[section][key] = value
            with self.subTest(key=key, value=value), self.assertRaises((TypeError, ValueError)):
                extract_weather(changed)

    def test_missing_or_wrong_structure(self):
        for changed in ([], {}, {**self.sample, "current": []}, {**self.sample, "utc_offset_seconds": 3600}):
            with self.subTest(changed=changed), self.assertRaises((TypeError, ValueError)):
                extract_weather(changed)

    def test_invalid_coordinates_do_not_make_request(self):
        with patch("robust_weather_api.urlopen") as request:
            with self.assertRaises(ValueError):
                fetch_weather(91, 0)
            request.assert_not_called()
        self.assertIn("timezone=GMT", build_weather_url(54.9783, -1.6178))

    def test_fetch_success_without_network(self):
        with patch("robust_weather_api.urlopen", return_value=BytesIO(json.dumps(self.sample).encode())) as request:
            self.assertEqual(fetch_weather(54.9783, -1.6178), self.sample)
            self.assertEqual(request.call_args.kwargs["timeout"], 10)

    def test_fetch_propagates_network_errors(self):
        errors = [URLError("offline"), TimeoutError("timeout"), HTTPError("url", 503, "unavailable", {}, None)]
        for error in errors:
            with self.subTest(error=error), patch("robust_weather_api.urlopen", side_effect=error):
                with self.assertRaises(type(error)):
                    fetch_weather(54.9783, -1.6178)

    def test_invalid_json_body(self):
        with patch("robust_weather_api.urlopen", return_value=BytesIO(b"not JSON")):
            with self.assertRaises(json.JSONDecodeError):
                fetch_weather(54.9783, -1.6178)


class TestCombinedPipeline(unittest.TestCase):
    def test_outputs_and_repeatability(self):
        with TemporaryDirectory() as folder:
            args = (INPUT / "weather_readings_extended.csv", INPUT / "sample_api_response.json", folder)
            first = ingest_sources(*args)
            before = (Path(folder) / "accepted.csv").read_bytes()
            second = ingest_sources(*args)
            self.assertEqual(first, second)
            self.assertEqual(before, (Path(folder) / "accepted.csv").read_bytes())
            self.assertEqual((first["accepted"], first["rejected"]), (6, 11))
            self.assertEqual(first["mean_temperature_c"], 13.05)
            with (Path(folder) / "accepted.csv").open(encoding="utf-8", newline="") as file:
                rows = list(csv.DictReader(file))
            self.assertEqual(len(rows), 6)
            self.assertEqual({r["data_kind"] for r in rows}, {"station observation", "weather model estimate"})

    def test_source_failure_does_not_hide_other_source(self):
        with TemporaryDirectory() as folder:
            summary = ingest_sources(INPUT / "missing.csv", INPUT / "sample_api_response.json", folder)
            self.assertEqual((summary["accepted"], summary["rejected"]), (1, 1))

    def test_duplicate_is_quarantined(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            text = (INPUT / "weather_readings.csv").read_text(encoding="utf-8")
            duplicate = root / "duplicate.csv"
            duplicate.write_text(text.rstrip() + "\n" + text.splitlines()[1] + "\n", encoding="utf-8")
            summary = ingest_sources(duplicate, INPUT / "sample_api_response.json", root / "output")
            self.assertEqual((summary["accepted"], summary["rejected"]), (9, 1))


if __name__ == "__main__":
    unittest.main()
