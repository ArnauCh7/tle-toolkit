"""Command-line interface: validate, list, filter and export TLE data."""

import argparse
import sys
from pathlib import Path

from tle_toolkit.analysis import summarize_orbit
from tle_toolkit.export import export_csv, export_json
from tle_toolkit.filtering import filter_records
from tle_toolkit.models import TLERecord
from tle_toolkit.pipeline import load_records

# Argument names that map one-to-one onto filter_records() keyword arguments.
FILTER_OPTIONS = (
    "name",
    "norad_id",
    "min_inclination",
    "max_inclination",
    "min_eccentricity",
    "max_eccentricity",
    "min_mean_motion",
    "max_mean_motion",
)

EXPORTERS = {"csv": export_csv, "json": export_json}

TABLE_HEADER = (
    f"{'NORAD':<7} {'NAME':<24} {'INCL(deg)':>9} {'ECC':>9} "
    f"{'REV/DAY':>12} {'PERIOD(min)':>11} {'PERIGEE(km)':>11} {'APOGEE(km)':>10}"
)


# ---------- argument parsing ----------

def _add_filter_arguments(parser: argparse.ArgumentParser) -> None:
    """Add the filter options (shared by the `filter` and `export` commands)."""
    group = parser.add_argument_group("filters (all optional, combined with AND)")
    group.add_argument("--name", help="text contained in the satellite name (ignores case)")
    group.add_argument("--norad-id", type=int, help="exact NORAD catalogue number")
    group.add_argument("--min-inclination", type=float, metavar="DEG")
    group.add_argument("--max-inclination", type=float, metavar="DEG")
    group.add_argument("--min-eccentricity", type=float)
    group.add_argument("--max-eccentricity", type=float)
    group.add_argument("--min-mean-motion", type=float, metavar="REV_PER_DAY")
    group.add_argument("--max-mean-motion", type=float, metavar="REV_PER_DAY")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tle-toolkit",
        description="Read, validate, filter and export satellite TLE data.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True, metavar="command")

    path_help = "a TLE file, or a folder of .tle/.txt files"

    validate = subparsers.add_parser("validate", help="check the data and report problems")
    validate.add_argument("path", type=Path, help=path_help)
    validate.set_defaults(handler=_cmd_validate)

    list_command = subparsers.add_parser("list", help="show a table of all satellites")
    list_command.add_argument("path", type=Path, help=path_help)
    list_command.set_defaults(handler=_cmd_list)

    filter_command = subparsers.add_parser("filter", help="show only the satellites that match")
    filter_command.add_argument("path", type=Path, help=path_help)
    _add_filter_arguments(filter_command)
    filter_command.set_defaults(handler=_cmd_filter)

    export = subparsers.add_parser("export", help="write satellites to a CSV or JSON file")
    export.add_argument("path", type=Path, help=path_help)
    export.add_argument("--format", choices=sorted(EXPORTERS), default="csv")
    export.add_argument("--output", type=Path, required=True, help="file to write")
    _add_filter_arguments(export)
    export.set_defaults(handler=_cmd_export)

    return parser


# ---------- helpers ----------

def _load(path: Path) -> list[TLERecord]:
    """Load records; mention skipped records on stderr without cluttering stdout."""
    records, errors = load_records(path)
    if errors:
        print(
            f"warning: {len(errors)} problem(s) found, affected records were skipped "
            "(run 'validate' for details)",
            file=sys.stderr,
        )
    return records


def _filter_from_args(records: list[TLERecord], args: argparse.Namespace) -> list[TLERecord]:
    filters = {option: getattr(args, option) for option in FILTER_OPTIONS}
    return filter_records(records, **filters)


def _format_row(record: TLERecord) -> str:
    summary = summarize_orbit(record)
    name = (record.name or "-")[:24]
    return (
        f"{record.sat_num:<7} {name:<24} {record.inclination:>9.4f} "
        f"{record.eccentricity:>9.7f} {record.mean_motion:>12.8f} "
        f"{summary.period_s / 60:>11.2f} {summary.perigee_altitude_km:>11.1f} "
        f"{summary.apogee_altitude_km:>10.1f}"
    )


def _print_table(records: list[TLERecord]) -> None:
    print(TABLE_HEADER)
    for record in records:
        print(_format_row(record))
    print(f"{len(records)} satellite(s)")


# ---------- commands (each returns the exit code) ----------

def _cmd_validate(args: argparse.Namespace) -> int:
    records, errors = load_records(args.path)
    for message in errors:
        print(message)
    print(f"{args.path}: {len(records)} valid record(s), {len(errors)} problem(s)")
    return 1 if errors else 0


def _cmd_list(args: argparse.Namespace) -> int:
    _print_table(_load(args.path))
    return 0


def _cmd_filter(args: argparse.Namespace) -> int:
    _print_table(_filter_from_args(_load(args.path), args))
    return 0


def _cmd_export(args: argparse.Namespace) -> int:
    records = _filter_from_args(_load(args.path), args)
    EXPORTERS[args.format](records, args.output)
    print(f"Exported {len(records)} record(s) to {args.output}")
    return 0


# ---------- entry point ----------

def main(argv: list[str] | None = None) -> int:
    """Run the CLI and return the exit code (0 = success).

    `argv` is the list of arguments without the program name; None means
    "use sys.argv", which is what a real run does. Tests pass their own list.
    """
    args = build_parser().parse_args(argv)
    try:
        return args.handler(args)
    except OSError as error:  # missing file, unreadable file, unwritable output...
        print(f"error: {error.strerror}: '{error.filename}'", file=sys.stderr)
        return 1