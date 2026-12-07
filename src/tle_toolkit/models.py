'''
Defines our TLERecord dataclass.
'''
from dataclasses import dataclass
from datetime import datetime
@dataclass
class TLERecord:
    # Identification
    name: str
    sat_num: int
    classification: str  # U = Unclassified
    launch_year: int | None # Last two digits of launch year
    launch_number: int | None # Launch number of the year
    launch_piece: str | None # Piece of the launch

    #Epoch
    epoch_year: int # Last two digits of year
    epoch_day: float # Day of the year and fractional portion of the day
    epoch_datetime: datetime

    #Line 1 orbital parameters
    first_time_derivative_mean_motion: float # Leading decimal point assumed
    second_time_derivative_mean_motion: float 
    bstar: float  # Leading decimal point assumed
    ephemeris_type: int 
    element_set_number: int 
    checksum_line1: int  # modulo = 10
    
    #Line 2 orbital parameters
    inclination: float # [degrees]
    raan: float # [degrees]
    eccentricity: float # Leading decimal point assumed
    arg_perigee: float # [degrees]
    mean_anomaly: float # [degrees]
    mean_motion: float # [revs/day]
    revolution_number: int # [Revs]
    checksum_line2: int # modulo 10

    #Original input
    raw_line1: str
    raw_line2: str 

@dataclass
class OrbitSummary:
    """Approximate orbit characteristics (two-body)."""
    sat_num: int
    period_s: float             # [s]
    semi_major_axis_km: float   # [km]
    eccentricity: float         # [-]
    inclination_deg: float      # [deg]
    perigee_radius_km: float    # [km], from Earth's centre
    apogee_radius_km: float     # [km], from Earth's centre
    perigee_altitude_km: float  # [km], above Earth's mean radius
    apogee_altitude_km: float   # [km], above Earth's mean radius