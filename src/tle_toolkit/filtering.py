'''
Filters satellite collections.
'''
from .models import TLERecord

def filter_records(
    records: list[TLERecord],
    *,
    name: str | None = None,
    norad_id: int | None = None,
    min_inclination: float | None = None,
    max_inclination: float | None = None,
    min_eccentricity: float | None = None,
    max_eccentricity: float | None = None,
    min_mean_motion: float | None = None,
    max_mean_motion: float | None = None,
    ) -> list[TLERecord]:
    """Return the records that satisfy every filter that was given.

    A filter left as None is not applied. Filters are combined with AND, so a
    record must pass all active filters to be kept. The input list is not
    modified, and the original order is preserved.

    Args:
        records: Records to filter.
        name: Case-insensitive substring of the satellite name. Records
            without a name (2-line TLEs) never match.
        norad_id: Exact NORAD catalogue number.
        min_inclination: Lower bound on inclination, in degrees (inclusive).
        max_inclination: Upper bound on inclination, in degrees (inclusive).
        min_eccentricity: Lower bound on eccentricity (inclusive).
        max_eccentricity: Upper bound on eccentricity (inclusive).
        min_mean_motion: Lower bound on mean motion, in rev/day (inclusive).
        max_mean_motion: Upper bound on mean motion, in rev/day (inclusive).

    Returns:
        A new list with the matching records. Empty if none match, including
        when a minimum is greater than its maximum.
    """
    result: list[TLERecord] = []

    for record in records:

        #Name filter
        if name is not None and name.lower() not in (record.name or "").lower():
            continue
        if norad_id is not None and record.sat_num != norad_id:
            continue
        if min_inclination is not None and record.inclination < min_inclination:
            continue
        if max_inclination is not None and record.inclination > max_inclination:
            continue
        if min_eccentricity is not None and record.eccentricity < min_eccentricity:
            continue
        if max_eccentricity is not None and record.eccentricity > max_eccentricity:
            continue
        if min_mean_motion is not None and record.mean_motion < min_mean_motion:
            continue
        if max_mean_motion is not None and record.mean_motion > max_mean_motion:
            continue

        result.append(record)

    return result