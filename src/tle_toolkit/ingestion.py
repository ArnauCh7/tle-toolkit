'''
Reads TLE files and retrieves data.
'''
from collections.abc import Iterator
from pathlib import Path

RawRecord = tuple[str | None, str, str]

def find_tle_files(directory: Path) -> list[Path]:
    """Return the .tle files in a directory, sorted by name."""
    return sorted(
        path for path in directory.iterdir()
        if path.suffix.lower() in {".tle", ".txt"}
    )

def read_tle_file(path: str | Path, errors: list[str]) -> Iterator[RawRecord]:
    """Yield (name, line1, line2) for each well-formed record in a TLE file.

    Malformed records are dropped and a message is appended to `errors`.
    """
    name: str | None = None
    line1: str | None = None
    line2: str | None = None

    with open(path, encoding="utf-8") as file:
        for line_number, raw in enumerate(file, start=1):
            line = raw.rstrip()
            if not line:
                continue

            if line.startswith("1 "):
                if line1 is not None:
                    errors.append(
                        f"[ingestion] file {path} line {line_number}: previous line 1 has no line 2, record dropped"
                    )
                    name = None
                line1 = line

            elif line.startswith("2 "):
                if line1 is None:
                    errors.append(
                        f"[ingestion] file {path} line {line_number}: line 2 without a line 1, dropped"
                    )
                    name = None
                else:
                    line2 = line
                    yield name, line1, line2
                    name, line1, line2 = None, None, None

            else:
                if line1 is not None:
                    errors.append(
                        f"[ingestion] file {path} line {line_number}: unexpected text between line 1 and line 2, record dropped"
                    )
                elif name is not None:
                    errors.append(f"[ingestion] file {path} name '{name}' has no TLE lines after it, dropped")
                name, line1 = line.strip(), None

    if line1 is not None:
        errors.append(f"[ingestion] file {path} ends after a line 1 with no line 2, record dropped")
    elif name is not None:
        errors.append(f"[ingestion] file {path} ends after name '{name}' with no TLE lines")