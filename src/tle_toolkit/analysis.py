'''
Calculates orbital quantities.
'''
import math
from .models import OrbitSummary, TLERecord

MU_EARTH_KM3_S2 = 398600.4418 #Earth's gravitational parameter, km^3/s^2
EARTH_RADIUS_KM = 6371 #Earth's mean radius, km
SECONDS_PER_DAY = 86400

def mean_motion_to_rad_per_s(mean_motion_rev_per_day: float) -> float:
    ''' Transforms mean motion units to rad/s'''
    return mean_motion_rev_per_day * ((2*math.pi)/SECONDS_PER_DAY)

def semi_major_axis_km(mean_motion_rev_per_day: float) -> float:
    ''' Calculates semimajor axis (a) in km'''
    n = mean_motion_to_rad_per_s(mean_motion_rev_per_day)
    a = (MU_EARTH_KM3_S2/(n**2))**(1/3)
    return a

def orbital_period_s(mean_motion_rev_per_day: float) -> float:
    ''' Orbital Period (T) in seconds'''
    return SECONDS_PER_DAY/mean_motion_to_rad_per_s(mean_motion_rev_per_day)

def perigee_radius_km(a_km: float, eccentricity: float) -> float:
    return a_km*(1-eccentricity)

def apogee_radius_km(a_km: float, eccentricity: float) -> float:
    return a_km*(1+eccentricity)

def summarize_orbit(record: TLERecord) -> OrbitSummary:
    """Approximate orbit characteristics from a TLE (two-body)."""
    a = semi_major_axis_km(record.mean_motion)
    r_perigee = perigee_radius_km(a, record.eccentricity)
    r_apogee = apogee_radius_km(a, record.eccentricity)

    return OrbitSummary(
        sat_num=record.sat_num,
        period_s=orbital_period_s(record.mean_motion),
        semi_major_axis_km=a,
        eccentricity=record.eccentricity,
        inclination_deg=record.inclination,
        perigee_radius_km=r_perigee,
        apogee_radius_km=r_apogee,
        perigee_altitude_km=r_perigee - EARTH_RADIUS_KM,
        apogee_altitude_km=r_apogee - EARTH_RADIUS_KM,
    )