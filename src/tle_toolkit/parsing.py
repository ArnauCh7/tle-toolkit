'''
Extracts orbital parameters.
'''
from datetime import datetime, timedelta, timezone

from tle_toolkit.models import TLERecord


def _parse_assumed_decimal(field: str) -> float:
    """Convert a field like ' 16538-3' (0.16538 x 10^-3) to a float."""
    field = field.strip()
    sign = -1.0 if field.startswith("-") else 1.0
    digits = field.lstrip("+-")[:-2]
    exponent = int(field[-2:])
    return sign * float(f"0.{digits}") * 10**exponent

def _optional_int(field: str) -> int | None:
    """Convert a fixed-width field to int, or None if it is blank."""
    field = field.strip()
    return int(field) if field else None

def _epoch_to_datetime(epoch_year: int, epoch_day: float) -> datetime:
    """Convert a two-digit year and day-of-year fraction to a UTC datetime."""
    year = 2000 + epoch_year if epoch_year < 57 else 1900 + epoch_year
    start_of_year = datetime(year, 1, 1, tzinfo=timezone.utc)
    return start_of_year + timedelta(days=epoch_day - 1)

def check_ranges(record: TLERecord) -> list[str]:
    """Return the physical-range violations of a record (empty list = fine)."""
    errors: list[str] = []

    if not 0 <= record.inclination <= 180:
        errors.append(f"inclination {record.inclination} outside [0, 180]")

    angles = [
        ("RAAN", record.raan),
        ("argument of perigee", record.arg_perigee),
        ("mean anomaly", record.mean_anomaly),
    ]
    for label, value in angles:
        if not 0 <= value < 360:
            errors.append(f"{label} {value} outside [0, 360)")

    if not 0 <= record.eccentricity < 1:
        errors.append(f"eccentricity {record.eccentricity} outside [0, 1)")

    if record.mean_motion <= 0:
        errors.append(f"mean motion {record.mean_motion} must be positive")

    if not 1 <= record.epoch_day < 367:
        errors.append(f"epoch day {record.epoch_day} outside [1, 367)")

    return errors


def parse_record(
    name: str | None, line1: str, line2: str, errors: list[str]
) -> TLERecord | None:
    """Build a TLERecord from two validated lines; return None on failure."""
    try:
        epoch_year = int(line1[18:20])
        epoch_day = float(line1[20:32])

        record = TLERecord(
            name=name,
            # Line 1
            sat_num=int(line1[2:7]),
            classification=line1[7],
            launch_year=_optional_int(line1[9:11]),
            launch_number=_optional_int(line1[11:14]),
            launch_piece=line1[14:17].strip() or None,
            epoch_year=epoch_year,
            epoch_day=epoch_day,
            epoch_datetime=_epoch_to_datetime(epoch_year, epoch_day),
            first_time_derivative_mean_motion=float(line1[33:43]),
            second_time_derivative_mean_motion=_parse_assumed_decimal(line1[44:52]),
            bstar=_parse_assumed_decimal(line1[53:61]),
            ephemeris_type=int(line1[62]),
            element_set_number=int(line1[64:68]),
            checksum_line1=int(line1[68]),
            # Line 2
            inclination=float(line2[8:16]),
            raan=float(line2[17:25]),
            eccentricity=float("0." + line2[26:33]),
            arg_perigee=float(line2[34:42]),
            mean_anomaly=float(line2[43:51]),
            mean_motion=float(line2[52:63]),
            revolution_number=int(line2[63:68]),
            checksum_line2=int(line2[68]),
            raw_line1=line1,
            raw_line2=line2,
        )
    except ValueError as error:
        errors.append(f"[parsing] satellite {line1[2:7]}: {error}")
        return None

    range_errors = check_ranges(record)
    if range_errors:
        for message in range_errors:
            errors.append(f"[parsing] satellite {record.sat_num}: {message}")
        return None

    return record