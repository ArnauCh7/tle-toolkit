import csv
import json
import subprocess
import sys

import pytest

from tle_toolkit.cli import main


@pytest.fixture
def sample_file(tmp_path, iss_tle, second_tle):
    """A valid TLE file with two satellites: ISS (inc 51.6) and TEST SAT (inc 98.7)."""
    name1, a1, a2 = iss_tle
    name2, b1, b2 = second_tle
    path = tmp_path / "sample.tle"
    path.write_text(f"{name1}\n{a1}\n{a2}\n{name2}\n{b1}\n{b2}\n", encoding="utf-8")
    return path


@pytest.fixture
def file_with_a_bad_record(tmp_path, iss_tle, second_tle):
    """The ISS is fine; TEST SAT has a wrong checksum on line 1."""
    name1, a1, a2 = iss_tle
    name2, b1, b2 = second_tle
    path = tmp_path / "bad.tle"
    path.write_text(f"{name1}\n{a1}\n{a2}\n{name2}\n{b1[:68]}0\n{b2}\n", encoding="utf-8")
    return path


# main() takes the arguments as a list and returns the exit code, so tests
# can call it directly; capsys captures what it prints.

# ---------- argument handling ----------

def test_help_exits_with_zero_and_lists_the_commands(capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(["--help"])

    assert exit_info.value.code == 0
    output = capsys.readouterr().out
    for command in ["validate", "list", "filter", "export"]:
        assert command in output


def test_missing_command_is_a_usage_error():
    with pytest.raises(SystemExit) as exit_info:
        main([])

    assert exit_info.value.code == 2


def test_unknown_command_is_a_usage_error():
    with pytest.raises(SystemExit) as exit_info:
        main(["fly"])

    assert exit_info.value.code == 2


def test_non_numeric_filter_value_is_a_usage_error(sample_file):
    with pytest.raises(SystemExit) as exit_info:
        main(["filter", str(sample_file), "--min-inclination", "abc"])

    assert exit_info.value.code == 2


def test_export_requires_an_output_file(sample_file):
    with pytest.raises(SystemExit) as exit_info:
        main(["export", str(sample_file)])

    assert exit_info.value.code == 2


# ---------- validate ----------

def test_validate_clean_file(sample_file, capsys):
    code = main(["validate", str(sample_file)])

    assert code == 0
    assert "2 valid record(s), 0 problem(s)" in capsys.readouterr().out


def test_validate_reports_problems_and_returns_1(file_with_a_bad_record, capsys):
    code = main(["validate", str(file_with_a_bad_record)])

    assert code == 1
    output = capsys.readouterr().out
    assert "[validation]" in output
    assert "1 valid record(s), 1 problem(s)" in output


# ---------- list ----------

def test_list_shows_every_satellite(sample_file, capsys):
    code = main(["list", str(sample_file)])

    assert code == 0
    output = capsys.readouterr().out
    assert "ISS (ZARYA)" in output
    assert "TEST SAT" in output
    assert "2 satellite(s)" in output


def test_list_a_directory(sample_file, capsys):
    code = main(["list", str(sample_file.parent)])

    assert code == 0
    assert "2 satellite(s)" in capsys.readouterr().out


def test_list_skips_bad_records_and_warns_on_stderr(file_with_a_bad_record, capsys):
    code = main(["list", str(file_with_a_bad_record)])

    captured = capsys.readouterr()
    assert code == 0
    assert "ISS (ZARYA)" in captured.out
    assert "TEST SAT" not in captured.out
    assert "warning" in captured.err
    assert "warning" not in captured.out  # data and warnings stay on separate streams


# ---------- filter ----------

def test_filter_by_inclination(sample_file, capsys):
    code = main(["filter", str(sample_file), "--min-inclination", "90"])

    output = capsys.readouterr().out
    assert code == 0
    assert "TEST SAT" in output
    assert "ISS (ZARYA)" not in output
    assert "1 satellite(s)" in output


def test_filter_by_name_ignores_case(sample_file, capsys):
    main(["filter", str(sample_file), "--name", "iss"])

    output = capsys.readouterr().out
    assert "ISS (ZARYA)" in output
    assert "TEST SAT" not in output


def test_filter_by_norad_id(sample_file, capsys):
    main(["filter", str(sample_file), "--norad-id", "25545"])

    assert "1 satellite(s)" in capsys.readouterr().out


def test_filter_with_no_match_is_not_an_error(sample_file, capsys):
    code = main(["filter", str(sample_file), "--name", "nothing"])

    assert code == 0
    assert "0 satellite(s)" in capsys.readouterr().out


def test_filters_combine(sample_file, capsys):
    main(["filter", str(sample_file), "--min-inclination", "40", "--max-mean-motion", "15"])

    output = capsys.readouterr().out
    assert "TEST SAT" in output           # 98.7 deg, 14.2 rev/day
    assert "ISS (ZARYA)" not in output    # 15.7 rev/day is too fast


# ---------- export ----------

def test_export_csv(sample_file, tmp_path, capsys):
    output_file = tmp_path / "out.csv"

    code = main(["export", str(sample_file), "--format", "csv", "--output", str(output_file)])

    assert code == 0
    assert "Exported 2 record(s)" in capsys.readouterr().out
    with open(output_file, newline="", encoding="utf-8") as file:
        assert len(list(csv.DictReader(file))) == 2


def test_export_defaults_to_csv(sample_file, tmp_path):
    output_file = tmp_path / "out.txt"

    main(["export", str(sample_file), "--output", str(output_file)])

    assert output_file.read_text(encoding="utf-8").startswith("name,sat_num")


def test_export_json(sample_file, tmp_path):
    output_file = tmp_path / "out.json"

    code = main(["export", str(sample_file), "--format", "json", "--output", str(output_file)])

    assert code == 0
    assert len(json.loads(output_file.read_text(encoding="utf-8"))) == 2


def test_export_applies_the_filters(sample_file, tmp_path):
    output_file = tmp_path / "out.json"

    main(["export", str(sample_file), "--format", "json", "--output", str(output_file),
          "--max-inclination", "60"])

    data = json.loads(output_file.read_text(encoding="utf-8"))
    assert [row["sat_num"] for row in data] == [25544]


def test_export_to_a_directory_is_a_clean_error(sample_file, tmp_path, capsys):
    code = main(["export", str(sample_file), "--output", str(tmp_path)])

    assert code == 1
    assert "error" in capsys.readouterr().err


# ---------- errors ----------

@pytest.mark.parametrize("command", ["validate", "list", "filter"])
def test_missing_input_file_is_a_clean_error(tmp_path, capsys, command):
    code = main([command, str(tmp_path / "nope.tle")])

    captured = capsys.readouterr()
    assert code == 1
    assert "error" in captured.err
    assert "Traceback" not in captured.err


# ---------- python -m ----------

def test_python_dash_m_passes_the_exit_code_through(tmp_path):
    """Runs the real program in a separate process, checking __main__.py too."""
    result = subprocess.run(
        [sys.executable, "-m", "tle_toolkit", "validate", str(tmp_path / "nope.tle")],
        capture_output=True,
        text=True,
    )

    assert result.returncode == 1
    assert "error" in result.stderr


def test_python_dash_m_help_works():
    result = subprocess.run(
        [sys.executable, "-m", "tle_toolkit", "--help"],
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    assert "validate" in result.stdout