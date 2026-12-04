'''
Executes the functions from the modules in the designed order. 
'''
from pathlib import Path
from .ingestion import read_tle_file, find_tle_files
from .validation import validate_record
from .parsing import parse_record
from .models import TLERecord

def load_file(path: Path, errors: list[str]) -> list[TLERecord]:
    """Ingest, validate and parse a single TLE file."""
    records: list[TLERecord] = []

    for name, line1, line2 in read_tle_file(path, errors):
        #Validate
        validation_errors = validate_record(line1=line1, line2=line2)
        if validation_errors:
            for message in validation_errors:
                errors.append(f"[validation] {path} satellite {line1[2:7]}: {message}")
            continue

        #Parse
        record = parse_record(name, line1, line2, errors)
        if record is None:
            continue
        records.append(record)

    return records

def load_records(path: str | Path) -> tuple[list[TLERecord], list[str]]:
    """Load records from a single TLE file or from every .tle file in a folder."""
    path = Path(path)
    errors: list[str] = []
    records: list[TLERecord] = []

    if path.is_dir():
        for file_path in find_tle_files(path):
            records.extend(load_file(file_path, errors))
    else:
        records.extend(load_file(path, errors))

    return records, errors
    