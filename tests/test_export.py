import csv
import json
from dataclasses import replace
from datetime import datetime

import pytest

from tle_toolkit.export import COLUMNS, export_csv, export_json, record_to_row


def read_csv(path) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def test_columns_have_no_duplicates_and_no_raw_lines():
    assert len(COLUMNS) == len(set(COLUMNS))
    assert "raw_line1" not in COLUMNS
    assert "raw_line2" not in COLUMNS


def test_row_has_exactly_the_declared_columns(iss_record):
    row = record_to_row(iss_record)

    assert list(row) == COLUMNS


def test_row_contains_record_and_derived_values(iss_record):
    row = record_to_row(iss_record)

    assert row["sat_num"] == 25544
    assert row["inclination"] == pytest.approx(51.6335)
    assert row["period_s"] == pytest.approx(5501.76, rel=1e-5)
    assert row["perigee_altitude_km"] < row["apogee_altitude_km"]


def test_epoch_is_an_iso_string(iss_record):
    row = record_to_row(iss_record)

    assert isinstance(row["epoch_datetime"], str)
    assert datetime.fromisoformat(row["epoch_datetime"]) == iss_record.epoch_datetime


# ---------- CSV ----------

def test_csv_header_and_rows(tmp_path, iss_record):
    path = tmp_path / "out.csv"

    export_csv([iss_record, replace(iss_record, sat_num=1)], path)

    rows = read_csv(path)
    assert len(rows) == 2
    assert list(rows[0]) == COLUMNS
    assert rows[0]["sat_num"] == "25544"   # CSV stores everything as text
    assert rows[1]["sat_num"] == "1"
    assert rows[0]["name"] == "ISS (ZARYA)"


def test_csv_none_becomes_an_empty_cell(tmp_path, iss_record):
    path = tmp_path / "out.csv"

    export_csv([replace(iss_record, name=None, launch_year=None)], path)

    row = read_csv(path)[0]
    assert row["name"] == ""
    assert row["launch_year"] == ""


def test_csv_with_no_records_still_has_a_header(tmp_path):
    path = tmp_path / "empty.csv"

    export_csv([], path)

    assert read_csv(path) == []
    assert path.read_text(encoding="utf-8").strip().split(",") == COLUMNS


def test_csv_overwrites_an_existing_file(tmp_path, iss_record):
    path = tmp_path / "out.csv"
    path.write_text("old content")

    export_csv([iss_record], path)

    assert len(read_csv(path)) == 1


# ---------- JSON ----------

def test_json_is_a_list_of_objects_with_real_types(tmp_path, iss_record):
    path = tmp_path / "out.json"

    export_json([iss_record], path)

    data = json.loads(path.read_text(encoding="utf-8"))
    assert len(data) == 1
    assert list(data[0]) == COLUMNS
    assert data[0]["sat_num"] == 25544          # still an int, unlike CSV
    assert data[0]["eccentricity"] == pytest.approx(0.0007976)


def test_json_none_becomes_null(tmp_path, iss_record):
    path = tmp_path / "out.json"

    export_json([replace(iss_record, name=None)], path)

    assert json.loads(path.read_text(encoding="utf-8"))[0]["name"] is None


def test_json_with_no_records_is_an_empty_list(tmp_path):
    path = tmp_path / "empty.json"

    export_json([], path)

    assert json.loads(path.read_text(encoding="utf-8")) == []


def test_json_epoch_round_trips(tmp_path, iss_record):
    path = tmp_path / "out.json"

    export_json([iss_record], path)

    epoch = json.loads(path.read_text(encoding="utf-8"))[0]["epoch_datetime"]
    assert datetime.fromisoformat(epoch) == iss_record.epoch_datetime