from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from tests.helpers import replace_char
from tle_toolkit.parsing import (
    _epoch_to_datetime,
    _parse_assumed_decimal,
    check_ranges,
    parse_record,
)

UTC = timezone.utc


# ---------- parse_record: every field of a known record ----------

def test_every_field_of_the_iss_record(iss_tle):
    name, line1, line2 = iss_tle
    errors: list[str] = []

    record = parse_record(name, line1, line2, errors)

    assert errors == []
    assert record is not None
    # identification
    assert record.name == "ISS (ZARYA)"
    assert record.sat_num == 25544
    assert record.classification == "U"
    assert record.launch_year == 98
    assert record.launch_number == 67
    assert record.launch_piece == "A"
    # epoch
    assert record.epoch_year == 4
    assert record.epoch_day == pytest.approx(236.56031392)
    assert abs(record.epoch_datetime - datetime(2004, 8, 23, 13, 26, 51, tzinfo=UTC)) < timedelta(seconds=1)
    # line 1 parameters
    assert record.first_time_derivative_mean_motion == pytest.approx(0.00020137)
    assert record.second_time_derivative_mean_motion == 0.0
    assert record.bstar == pytest.approx(1.6538e-4)
    assert record.ephemeris_type == 0
    assert record.element_set_number == 513
    assert record.checksum_line1 == 5
    # line 2 parameters
    assert record.inclination == pytest.approx(51.6335)
    assert record.raan == pytest.approx(344.7760)
    assert record.eccentricity == pytest.approx(0.0007976)
    assert record.arg_perigee == pytest.approx(126.2523)
    assert record.mean_anomaly == pytest.approx(325.9359)
    assert record.mean_motion == pytest.approx(15.70406856)
    assert record.revolution_number == 32890
    assert record.checksum_line2 == 6
    # raw input is kept untouched
    assert record.raw_line1 == line1
    assert record.raw_line2 == line2


def test_negative_values_and_padded_revolution_number(second_tle):
    name, line1, line2 = second_tle

    record = parse_record(name, line1, line2, [])

    assert record is not None
    assert record.first_time_derivative_mean_motion == pytest.approx(-1.23e-6)
    assert record.bstar == pytest.approx(-1.1606e-5)
    assert record.revolution_number == 12  # was "   12" in the line
    assert record.element_set_number == 999


def test_missing_name_stays_none(iss_tle):
    _, line1, line2 = iss_tle

    record = parse_record(None, line1, line2, [])

    assert record is not None
    assert record.name is None


def test_blank_launch_fields_become_none(iss_tle):
    _, line1, line2 = iss_tle
    blank = line1[:9] + " " * 8 + line1[17:]

    record = parse_record(None, blank, line2, [])

    assert record is not None
    assert record.launch_year is None
    assert record.launch_number is None
    assert record.launch_piece is None


# ---------- parse_record: failures are reported, not raised ----------

def test_non_numeric_field_returns_none_and_reports(iss_tle):
    name, line1, line2 = iss_tle
    bad = replace_char(line2, 9, "X")  # " X1.6335" is not a float
    errors: list[str] = []

    record = parse_record(name, line1, bad, errors)

    assert record is None
    assert len(errors) == 1
    assert "[parsing]" in errors[0]


def test_out_of_range_value_returns_none_and_reports(iss_tle):
    name, line1, line2 = iss_tle
    bad = line2[:43] + "400.0000" + line2[51:]  # mean anomaly 400 deg
    errors: list[str] = []

    record = parse_record(name, line1, bad, errors)

    assert record is None
    assert len(errors) == 1
    assert "mean anomaly" in errors[0]


# ---------- _parse_assumed_decimal ----------

@pytest.mark.parametrize(
    "field, expected",
    [
        (" 16538-3", 1.6538e-4),    # 0.16538 x 10^-3
        ("-11606-4", -1.1606e-5),   # negative sign
        (" 00000-0", 0.0),
        (" 00000+0", 0.0),
        (" 10000+1", 1.0),          # positive exponent: 0.1 x 10^1
        ("+12345-2", 1.2345e-3),    # explicit plus sign
    ],
)
def test_assumed_decimal(field, expected):
    assert _parse_assumed_decimal(field) == pytest.approx(expected)


# ---------- _epoch_to_datetime ----------

def test_epoch_is_utc_and_correct_for_iss():
    result = _epoch_to_datetime(4, 236.56031392)

    assert result.tzinfo == UTC
    assert (result.year, result.month, result.day, result.hour) == (2004, 8, 23, 13)


def test_day_one_is_january_first_at_midnight():
    assert _epoch_to_datetime(4, 1.0) == datetime(2004, 1, 1, tzinfo=UTC)


def test_day_366_exists_in_a_leap_year():
    assert _epoch_to_datetime(4, 366.0) == datetime(2004, 12, 31, tzinfo=UTC)  # 2004 is leap


def test_day_365_is_the_last_day_of_a_normal_year():
    assert _epoch_to_datetime(5, 365.0) == datetime(2005, 12, 31, tzinfo=UTC)


def test_fraction_of_the_day():
    assert _epoch_to_datetime(4, 1.5) == datetime(2004, 1, 1, 12, tzinfo=UTC)


@pytest.mark.parametrize(
    "two_digit_year, full_year",
    [(0, 2000), (56, 2056), (57, 1957), (99, 1999)],
)
def test_two_digit_year_pivot(two_digit_year, full_year):
    assert _epoch_to_datetime(two_digit_year, 1.0).year == full_year


# ---------- check_ranges ----------

def test_valid_record_has_no_range_errors(iss_record):
    assert check_ranges(iss_record) == []


@pytest.mark.parametrize(
    "field, value, is_valid",
    [
        ("inclination", 0.0, True),
        ("inclination", 180.0, True),
        ("inclination", 180.1, False),
        ("inclination", -0.1, False),
        ("raan", 0.0, True),
        ("raan", 359.9999, True),
        ("raan", 360.0, False),
        ("arg_perigee", 360.0, False),
        ("mean_anomaly", 360.0, False),
        ("mean_anomaly", -1.0, False),
        ("eccentricity", 0.0, True),
        ("eccentricity", 0.9999999, True),
        ("eccentricity", 1.0, False),
        ("mean_motion", 0.0, False),
        ("mean_motion", 0.001, True),
        ("epoch_day", 1.0, True),
        ("epoch_day", 0.99, False),
        ("epoch_day", 366.99, True),
        ("epoch_day", 367.0, False),
    ],
)
def test_range_boundaries(iss_record, field, value, is_valid):
    record = replace(iss_record, **{field: value})  # copy with ONE field changed

    assert (check_ranges(record) == []) is is_valid


def test_every_violation_is_reported(iss_record):
    record = replace(iss_record, inclination=200.0, mean_motion=0.0)

    assert len(check_ranges(record)) == 2