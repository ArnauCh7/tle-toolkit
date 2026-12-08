"""Fixtures shared by every test file (pytest loads this file automatically).

A test uses a fixture by naming it as an argument.
"""

import pytest

from tle_toolkit.parsing import parse_record

# Real TLE: the ISS in 2004 (checksums 5 and 6).
ISS_NAME = "ISS (ZARYA)"
ISS_LINE1 = "1 25544U 98067A   04236.56031392  .00020137  00000-0  16538-3 0  5135"
ISS_LINE2 = "2 25544  51.6335 344.7760 0007976 126.2523 325.9359 15.70406856328906"

# Hand-made TLE chosen to cover what the ISS record does not: negative
# first derivative and BSTAR, a different satellite number, and a revolution
# number with leading spaces. Checksums were computed and validated.
SECOND_NAME = "TEST SAT"
SECOND_LINE1 = "1 25545U 98067B   04237.50000000 -.00000123  00000-0 -11606-4 0  9998"
SECOND_LINE2 = "2 25545  98.7000  10.0000 0012345  90.0000 270.0000 14.20000000   121"


@pytest.fixture
def iss_tle() -> tuple[str, str, str]:
    """(name, line1, line2) of the ISS record."""
    return ISS_NAME, ISS_LINE1, ISS_LINE2


@pytest.fixture
def second_tle() -> tuple[str, str, str]:
    """(name, line1, line2) of the second test record."""
    return SECOND_NAME, SECOND_LINE1, SECOND_LINE2


@pytest.fixture
def iss_record():
    """The ISS record, already parsed into a TLERecord."""
    errors: list[str] = []
    record = parse_record(ISS_NAME, ISS_LINE1, ISS_LINE2, errors)
    assert record is not None and errors == []  # the fixture itself must be sound
    return record