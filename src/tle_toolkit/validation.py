'''
Validates TLE records and checksums.
'''

LINE_LENGTH = 69
NUMBERS = "0123456789"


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

    if not line.startswith(f"{line_id} "):
        errors.append(f"Line {line_id}: must start with '{line_id} '")

    if line[68] not in NUMBERS:
        errors.append(f"Line {line_id}: checksum character '{line[68]}' is not a digit")
    elif int(line[68]) != calculate_checksum(line):
        errors.append(
            f"Line {line_id}: checksum is {line[68]}, calculated {calculate_checksum(line)}"
        )

    return errors, True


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