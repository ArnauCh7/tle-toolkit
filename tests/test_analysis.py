from dataclasses import replace

import pytest

from tle_toolkit.analysis import (
    apogee_radius_km,
    mean_motion_to_rad_per_s,
    orbital_period_s,
    perigee_radius_km,
    semi_major_axis_km,
    summarize_orbit,
)

# Reference values worked out independently of the code under test:
#   1 rev/day            -> 2*pi / 86400 = 7.27220521664e-5 rad/s
#   period of 1 rev/day  -> exactly 86400 s
#   a for a 86400 s orbit -> (mu * (T / 2pi)^2)^(1/3) ~= 42241 km (hand calculation)
#   ISS 2004 (15.70406856 rev/day) -> T = 86400 / 15.70406856 ~= 5501.76 s, a ~= 6736 km


def test_mean_motion_conversion():
    assert mean_motion_to_rad_per_s(1.0) == pytest.approx(7.27220521664e-5)


def test_period_of_one_revolution_per_day():
    assert orbital_period_s(1.0) == pytest.approx(86400)


def test_period_of_the_iss():
    assert orbital_period_s(15.70406856) == pytest.approx(5501.76, rel=1e-5)


def test_semi_major_axis_of_a_one_day_orbit():
    assert semi_major_axis_km(1.0) == pytest.approx(42241, rel=1e-3)


def test_semi_major_axis_of_the_iss():
    assert semi_major_axis_km(15.70406856) == pytest.approx(6736, rel=1e-3)


def test_faster_orbits_are_lower():
    assert semi_major_axis_km(15.0) < semi_major_axis_km(2.0)


def test_perigee_and_apogee_radius():
    assert perigee_radius_km(7000.0, 0.1) == pytest.approx(6300.0)
    assert apogee_radius_km(7000.0, 0.1) == pytest.approx(7700.0)


def test_circular_orbit_has_equal_radii():
    assert perigee_radius_km(7000.0, 0.0) == apogee_radius_km(7000.0, 0.0) == 7000.0


def test_summary_of_the_iss(iss_record):
    summary = summarize_orbit(iss_record)

    assert summary.sat_num == 25544
    assert summary.period_s == pytest.approx(5501.76, rel=1e-5)
    assert summary.semi_major_axis_km == pytest.approx(6736, rel=1e-3)
    assert summary.eccentricity == iss_record.eccentricity
    assert summary.inclination_deg == iss_record.inclination
    assert summary.perigee_altitude_km == pytest.approx(359.5, abs=1.5)
    assert summary.apogee_altitude_km == pytest.approx(370.3, abs=1.5)


def test_altitude_is_radius_minus_earth_radius(iss_record):
    summary = summarize_orbit(iss_record)

    assert summary.perigee_altitude_km == pytest.approx(summary.perigee_radius_km - 6371.0)
    assert summary.apogee_altitude_km == pytest.approx(summary.apogee_radius_km - 6371.0)


def test_summary_of_a_circular_orbit(iss_record):
    summary = summarize_orbit(replace(iss_record, eccentricity=0.0))

    assert summary.perigee_altitude_km == summary.apogee_altitude_km
    assert summary.perigee_radius_km == summary.semi_major_axis_km