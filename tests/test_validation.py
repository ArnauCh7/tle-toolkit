import pytest

from tests.helpers import fix_checksum, replace_char
from tle_toolkit.validation import calculate_checksum, validate_record


# ---------- calculate_checksum ----------

def test_checksum_of_real_lines(iss_tle):
    """5 and 6 are the checksum digits printed on the real ISS lines."""
    _, line1, line2 = iss_tle
    assert calculate_checksum(line1) == 5
    assert calculate_checksum(line2) == 6


@pytest.mark.parametrize(
    "text, expected",
    [
        ("-", 1),            # a minus sign counts as 1
        ("A1B2+ .", 3),      # letters, '+', space and '.' count as 0
        ("99", 8),           # 18 % 10
        ("55", 0),           # 10 % 10
    ],
)
def test_checksum_rules(text, expected):
    assert calculate_checksum(text) == expected


def test_checksum_ignores_the_checksum_character(iss_tle):
    _, line1, _ = iss_tle
    assert calculate_checksum(line1) == calculate_checksum(line1[:68] + "9")


# ---------- validate_record: valid input ----------

def test_valid_records_have_no_errors(iss_tle, second_tle):
    assert validate_record(iss_tle[1], iss_tle[2]) == []
    assert validate_record(second_tle[1], second_tle[2]) == []


def test_blank_launch_fields_are_accepted(iss_tle):
    _, line1, line2 = iss_tle
    blank_launch = fix_checksum(line1[:9] + " " * 8 + line1[17:])

    assert validate_record(blank_launch, line2) == []


# ---------- validate_record: length ----------

def test_short_line_reports_only_the_length(iss_tle):
    _, line1, line2 = iss_tle

    errors = validate_record(line1, line2[:-1])

    assert len(errors) == 1
    assert "length" in errors[0]


def test_long_line_reports_only_the_length(iss_tle):
    _, line1, line2 = iss_tle

    errors = validate_record(line1 + " ", line2)

    assert len(errors) == 1
    assert "length" in errors[0]


# ---------- validate_record: checksum ----------

def test_wrong_checksum_digit_is_reported(iss_tle):
    _, line1, line2 = iss_tle

    errors = validate_record(line1[:68] + "0", line2)  # real checksum is 5

    assert len(errors) == 1
    assert "checksum" in errors[0]


def test_corrupted_digit_in_the_body_breaks_the_checksum(iss_tle):
    _, line1, line2 = iss_tle
    corrupted = replace_char(line1, 20, "9")  # epoch day 2xx -> 9xx

    errors = validate_record(corrupted, line2)

    assert len(errors) == 1
    assert "checksum" in errors[0]


def test_non_digit_checksum_character(iss_tle):
    _, line1, line2 = iss_tle

    errors = validate_record(line1, line2[:68] + "X")

    assert any("not a digit" in message for message in errors)


# ---------- validate_record: catalogue numbers ----------

def test_different_catalogue_numbers_are_reported(iss_tle):
    _, line1, line2 = iss_tle
    other = fix_checksum(line2[:2] + "25545" + line2[7:])  # keeps checksum valid

    errors = validate_record(line1, other)

    assert len(errors) == 1
    assert "Catalogue numbers differ" in errors[0]


def test_catalogue_check_still_runs_when_a_checksum_fails(iss_tle):
    """Both problems must be reported, not just the first one."""
    _, line1, line2 = iss_tle
    other = line2[:2] + "25545" + line2[7:]  # checksum NOT fixed

    errors = validate_record(line1, other)

    assert any("checksum" in message for message in errors)
    assert any("Catalogue numbers differ" in message for message in errors)


# ---------- validate_record: field formats (regex) ----------

def test_letter_in_a_numeric_field_is_a_format_error(iss_tle):
    _, line1, line2 = iss_tle
    bad = fix_checksum(replace_char(line2, 9, "X"))  # inside the inclination

    errors = validate_record(line1, bad)

    assert len(errors) == 1
    assert "format" in errors[0]


def test_swapped_lines_are_rejected(iss_tle):
    _, line1, line2 = iss_tle
    assert validate_record(line2, line1) != []


# Separator columns that must be blank (0-based indexes).
LINE1_SEPARATORS = [1, 8, 17, 32, 43, 52, 61, 63]
LINE2_SEPARATORS = [1, 7, 16, 25, 33, 42, 51]


@pytest.mark.parametrize("index", LINE1_SEPARATORS)
def test_line1_separator_must_be_blank(iss_tle, index):
    _, line1, line2 = iss_tle
    bad = replace_char(line1, index, "X")  # 'X' and ' ' both add 0 to the checksum

    errors = validate_record(bad, line2)

    assert len(errors) == 1
    assert "format" in errors[0]


@pytest.mark.parametrize("index", LINE2_SEPARATORS)
def test_line2_separator_must_be_blank(iss_tle, index):
    _, line1, line2 = iss_tle
    bad = replace_char(line2, index, "X")

    errors = validate_record(line1, bad)

    assert len(errors) == 1
    assert "format" in errors[0]