"""Export parsed TLE records, plus their approximate derived orbit values, to CSV or JSON.
"""
import csv
import json
from dataclasses import asdict, fields
from pathlib import Path

from tle_toolkit.analysis import summarize_orbit
from tle_toolkit.models import OrbitSummary, TLERecord

# Raw TLE lines make the table very wide and add nothing a spreadsheet user needs.
_DROPPED_RECORD_FIELDS = {"raw_line1", "raw_line2"}
# OrbitSummary repeats these three; the record already provides them.
_DUPLICATED_SUMMARY_FIELDS = {"sat_num", "eccentricity", "inclination_deg"}

_RECORD_COLUMNS = [
    field.name for field in fields(TLERecord) if field.name not in _DROPPED_RECORD_FIELDS
]
_SUMMARY_COLUMNS = [
    field.name for field in fields(OrbitSummary) if field.name not in _DUPLICATED_SUMMARY_FIELDS
]

# Single source of truth for the column order, used by both writers
COLUMNS = _RECORD_COLUMNS + _SUMMARY_COLUMNS


def record_to_row(record: TLERecord) -> dict[str, object]:
    """Flatten one record, plus its derived orbit values, into a dict keyed by COLUMNS.

    The epoch becomes an ISO 8601 string, because JSON cannot store a datetime.
    Fields that are None (no name, blank launch fields) stay None: they
    become an empty cell in CSV and null in JSON.
    """
    record_values = asdict(record)
    summary_values = asdict(summarize_orbit(record))

    row = {column: record_values[column] for column in _RECORD_COLUMNS}
    row.update({column: summary_values[column] for column in _SUMMARY_COLUMNS})
    row["epoch_datetime"] = record.epoch_datetime.isoformat()
    return row


def export_csv(records: list[TLERecord], path: str | Path) -> None:
    """Write records to a CSV file (header row first). Overwrites an existing file."""
    # newline="" lets the csv module control line endings; without it some
    # systems end up with blank lines between rows.
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(record_to_row(record) for record in records)


def export_json(records: list[TLERecord], path: str | Path) -> None:
    """Write records to a JSON file as a list of objects. Overwrites an existing file."""
    rows = [record_to_row(record) for record in records]
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        json.dump(rows, file, indent=2, ensure_ascii=False)