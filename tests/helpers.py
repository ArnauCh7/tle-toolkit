"""Small helpers shared by the test files (plain functions, not fixtures)."""

from tle_toolkit.validation import calculate_checksum


def replace_char(line: str, index: int, char: str) -> str:
    """Return `line` with the character at `index` replaced by `char`."""
    return line[:index] + char + line[index + 1:]


def fix_checksum(line: str) -> str:
    """Return `line` with its last character set to the correct checksum.

    Used to build lines where ONLY the thing under test is wrong: after
    editing a field, the checksum would also break and add a second error.
    """
    return line[:68] + str(calculate_checksum(line))