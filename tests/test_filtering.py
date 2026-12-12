from dataclasses import replace

import pytest

from tle_toolkit.filtering import filter_records


@pytest.fixture
def sats(iss_record):
    """Three clearly different satellites, built from the ISS record."""
    iss = iss_record  # ISS (ZARYA), 25544, inc 51.6335, ecc 0.0007976, 15.704 rev/day
    polar = replace(
        iss_record, name="NOAA POLAR", sat_num=1001,
        inclination=98.7, eccentricity=0.0012, mean_motion=14.2,
    )
    geo = replace(
        iss_record, name=None, sat_num=2002,  # a 2-line record: no name
        inclination=0.05, eccentricity=0.0002, mean_motion=1.0027,
    )
    return [iss, polar, geo]


def sat_nums(records) -> list[int]:
    return [record.sat_num for record in records]


# ---------- no filters / immutability ----------

def test_no_filters_keeps_everything_in_order(sats):
    assert filter_records(sats) == sats


def test_returns_a_new_list_and_leaves_the_input_alone(sats):
    original = list(sats)

    result = filter_records(sats, norad_id=1001)

    assert result is not sats
    assert sats == original


def test_filters_must_be_passed_by_keyword(sats):
    with pytest.raises(TypeError):
        filter_records(sats, "iss")  # the bare * in the signature forbids this


# ---------- name ----------

@pytest.mark.parametrize("text", ["iss", "ISS", "Zarya", "(ZARYA)"])
def test_name_matches_a_substring_ignoring_case(sats, text):
    assert sat_nums(filter_records(sats, name=text)) == [25544]


def test_name_without_match_gives_an_empty_list(sats):
    assert filter_records(sats, name="nothing like this") == []


def test_records_without_a_name_never_match_and_never_crash(sats):
    # sats contains a record with name=None; the filter must simply skip it
    assert 2002 not in sat_nums(filter_records(sats, name="a"))


# ---------- norad id ----------

def test_norad_id_is_an_exact_match(sats):
    assert sat_nums(filter_records(sats, norad_id=1001)) == [1001]
    assert filter_records(sats, norad_id=100) == []


# ---------- ranges ----------

def test_min_inclination_only(sats):
    assert sat_nums(filter_records(sats, min_inclination=40)) == [25544, 1001]


def test_max_inclination_only(sats):
    assert sat_nums(filter_records(sats, max_inclination=60)) == [25544, 2002]


def test_inclination_between_two_bounds(sats):
    assert sat_nums(filter_records(sats, min_inclination=40, max_inclination=60)) == [25544]


def test_bounds_are_inclusive(sats):
    assert sat_nums(filter_records(sats, min_inclination=51.6335, max_inclination=51.6335)) == [25544]


def test_a_maximum_of_zero_is_an_active_filter(sats):
    """0 is falsy in Python, but it is a real value, not 'filter off'.

    Only maximums can show this with real data: a minimum of 0 excludes
    nothing anyway, so 'active' and 'off' would look the same.
    """
    assert filter_records(sats, max_inclination=0) == []   # all are above 0 deg
    assert filter_records(sats, max_eccentricity=0) == []
    assert filter_records(sats, max_mean_motion=0) == []


def test_eccentricity_bounds(sats):
    assert sat_nums(filter_records(sats, min_eccentricity=0.001)) == [1001]
    assert sat_nums(filter_records(sats, max_eccentricity=0.0005)) == [2002]


def test_mean_motion_separates_leo_from_geo(sats):
    assert sat_nums(filter_records(sats, min_mean_motion=11)) == [25544, 1001]
    assert sat_nums(filter_records(sats, max_mean_motion=2)) == [2002]


# ---------- combinations ----------

def test_filters_are_combined_with_and(sats):
    result = filter_records(sats, min_inclination=40, max_mean_motion=15)

    assert sat_nums(result) == [1001]  # the ISS has inclination 51.6 but 15.7 rev/day


def test_min_greater_than_max_gives_an_empty_list(sats):
    assert filter_records(sats, min_inclination=80, max_inclination=10) == []


def test_empty_input(sats):
    assert filter_records([], name="iss", min_inclination=0) == []