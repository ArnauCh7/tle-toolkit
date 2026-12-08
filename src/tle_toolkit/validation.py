'''
Validates TLE records and checksums.
'''
import re

LINE_LENGTH = 69
NUMBERS = "0123456789"

#TODO for v0.2.0: the regex patterns will be selected upon selection of the type of message if it is not TLE
#* TLE:
LINE1_PATTERN = re.compile(
    r"1 "                              # line number
    r"[0-9]{5}[UCS] "                  # catalogue number, classification
    r"[0-9 ]{5}[A-Z ]{3} "              # launch year + number, piece
    r"[0-9]{2}[0-9]{3}\.[0-9]{8} "     # epoch year, epoch day
    r"[ +-]\.[0-9]{8} "                # first derivative of mean motion
    r"[ +-][0-9]{5}[+-][0-9] "         # second derivative (assumed decimal)
    r"[ +-][0-9]{5}[+-][0-9] "         # BSTAR (assumed decimal)
    r"[0-9] "                          # ephemeris type
    r"[ 0-9]{4}"                       # element set number
    r"[0-9]"                           # checksum
)

LINE2_PATTERN = re.compile(
    r"2 "                      # line number
    r"[0-9]{5} "               # catalogue number
    r"[ 0-9]{3}\.[0-9]{4} "    # inclination
    r"[ 0-9]{3}\.[0-9]{4} "    # RAAN
    r"[0-9]{7} "               # eccentricity (assumed decimal)
    r"[ 0-9]{3}\.[0-9]{4} "    # argument of perigee
    r"[ 0-9]{3}\.[0-9]{4} "    # mean anomaly
    r"[ 0-9]{2}\.[0-9]{8}"     # mean motion
    r"[ 0-9]{5}"               # revolution number
    r"[0-9]"                   # checksum
)

LINE_PATTERNS = {"1": LINE1_PATTERN, "2": LINE2_PATTERN}

# Helper unction definition
def calculate_checksum(line: str) -> int:
    """Checksum TLE line: sum of digits in the first 68 characters
    (each '-' counts as 1, everything else as 0), modulo 10."""
    total = 0
    for char in line[:68]:
        if char in NUMBERS:
            total += int(char)
        elif char == "-":
            total += 1
    return total % 10


def _validate_line(line: str, line_id: str) -> tuple[list[str], bool]:
    """Return the problems found in one TLE line (empty list = no problems)."""
    if len(line) != LINE_LENGTH:
        return [f"Line {line_id}: length is {len(line)}, expected {LINE_LENGTH}"], False

    errors: list[str] = []

    if not LINE_PATTERNS[line_id].fullmatch(line):
        errors.append(f"Line {line_id}: fields do not match the TLE format")

    if line[68] not in NUMBERS:
        errors.append(f"Line {line_id}: checksum character '{line[68]}' is not a digit")
    elif int(line[68]) != calculate_checksum(line):
        errors.append(
            f"Line {line_id}: checksum is {line[68]}, calculated {calculate_checksum(line)}"
        )

    return errors, True

# Main section function
def validate_record(line1: str, line2: str) -> list[str]:
    """Return all problems found in a TLE record (empty list = valid)."""
    errors1, length1_ok = _validate_line(line1, "1")
    errors2, length2_ok = _validate_line(line2, "2")
    errors = errors1 + errors2
 
    if length1_ok and length2_ok and line1[2:7] != line2[2:7]:
        errors.append(
            f"Catalogue numbers differ: '{line1[2:7]}' vs '{line2[2:7]}'"
        )

    return errors