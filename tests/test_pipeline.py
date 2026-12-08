import pytest

from tests.helpers import fix_checksum
from tle_toolkit.pipeline import load_records


def write_file(path, text: str):
    path.write_text(text, encoding="utf-8")
    return path


def test_single_file_with_valid_records(tmp_path, iss_tle, second_tle):
    name1, a1, a2 = iss_tle
    name2, b1, b2 = second_tle
    path = write_file(tmp_path / "sats.tle", f"{name1}\n{a1}\n{a2}\n{name2}\n{b1}\n{b2}\n")

    records, errors = load_records(path)

    assert [r.sat_num for r in records] == [25544, 25545]
    assert [r.name for r in records] == ["ISS (ZARYA)", "TEST SAT"]
    assert errors == []


def test_two_line_records_get_no_name(tmp_path, iss_tle):
    _, line1, line2 = iss_tle
    path = write_file(tmp_path / "noname.tle", f"{line1}\n{line2}\n")

    records, errors = load_records(path)

    assert len(records) == 1
    assert records[0].name is None
    assert errors == []


def test_directory_loads_every_file_in_order(tmp_path, iss_tle, second_tle):
    name1, a1, a2 = iss_tle
    name2, b1, b2 = second_tle
    write_file(tmp_path / "a.tle", f"{name1}\n{a1}\n{a2}\n")
    write_file(tmp_path / "b.tle", f"{name2}\n{b1}\n{b2}\n")

    records, errors = load_records(tmp_path)

    assert [r.sat_num for r in records] == [25544, 25545]
    assert errors == []


def test_directory_without_tle_files_gives_no_records(tmp_path):
    (tmp_path / "readme.md").write_text("not a TLE file")

    records, _ = load_records(tmp_path)

    assert records == []


def test_missing_path_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_records(tmp_path / "nope.tle")


def test_invalid_record_does_not_stop_the_others(tmp_path, iss_tle, second_tle):
    """The core promise of the pipeline: bad satellites are dropped and reported."""
    name1, a1, a2 = iss_tle
    name2, b1, b2 = second_tle
    corrupted_b1 = b1[:68] + "0"  # wrong checksum (the right one is 8)
    text = (
        f"{name1}\n{a1}\n{a2}\n"
        f"{name2}\n{corrupted_b1}\n{b2}\n"
        f"{name1}\n{a1}\n{a2}\n"
    )
    path = write_file(tmp_path / "mixed.tle", text)

    records, errors = load_records(path)

    assert [r.sat_num for r in records] == [25544, 25544]
    assert len(errors) == 1
    assert "[validation]" in errors[0]
    assert "25545" in errors[0]


def test_record_that_fails_parsing_is_dropped_and_reported(tmp_path, iss_tle):
    """Valid format and checksum, but mean anomaly 400 deg: caught by parsing."""
    name, line1, line2 = iss_tle
    out_of_range = fix_checksum(line2[:43] + "400.0000" + line2[51:])
    text = f"{name}\n{line1}\n{line2}\nBAD\n{line1}\n{out_of_range}\n"
    path = write_file(tmp_path / "range.tle", text)

    records, errors = load_records(path)

    assert len(records) == 1
    assert len(errors) == 1
    assert "[parsing]" in errors[0]


def test_ingestion_errors_are_collected_too(tmp_path, iss_tle):
    name, line1, line2 = iss_tle
    path = write_file(tmp_path / "orphan.tle", f"{line2}\n{name}\n{line1}\n{line2}\n")

    records, errors = load_records(path)

    assert len(records) == 1
    assert len(errors) == 1
    assert "[ingestion]" in errors[0]


def test_errors_from_several_files_are_combined(tmp_path, iss_tle):
    name, line1, line2 = iss_tle
    write_file(tmp_path / "a.tle", f"{name}\n{line1[:68]}0\n{line2}\n")  # bad checksum
    write_file(tmp_path / "b.tle", f"{name}\n{line1}\n{line2[:-1]}\n")   # short line

    records, errors = load_records(tmp_path)

    assert records == []
    assert len(errors) == 2