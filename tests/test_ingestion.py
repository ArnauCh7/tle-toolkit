import pytest

from tle_toolkit.ingestion import find_tle_files, read_tle_file


def write_file(path, text: str):
    path.write_text(text, encoding="utf-8")
    return path


def read_all(path):
    """Consume the generator and return (records, errors)."""
    errors: list[str] = []
    records = list(read_tle_file(path, errors))
    return records, errors


def test_three_line_record(tmp_path, iss_tle):
    name, line1, line2 = iss_tle
    path = write_file(tmp_path / "iss.tle", f"{name}\n{line1}\n{line2}\n")

    records, errors = read_all(path)

    assert records == [(name, line1, line2)]
    assert errors == []


def test_two_line_record_has_no_name(tmp_path, iss_tle):
    _, line1, line2 = iss_tle
    path = write_file(tmp_path / "iss.tle", f"{line1}\n{line2}\n")

    records, errors = read_all(path)

    assert records == [(None, line1, line2)]
    assert errors == []


def test_multiple_records_keep_their_order(tmp_path, iss_tle, second_tle):
    name1, a1, a2 = iss_tle
    name2, b1, b2 = second_tle
    path = write_file(tmp_path / "two.tle", f"{name1}\n{a1}\n{a2}\n{name2}\n{b1}\n{b2}\n")

    records, errors = read_all(path)

    assert records == [(name1, a1, a2), (name2, b1, b2)]
    assert errors == []


def test_mixed_two_and_three_line_records(tmp_path, iss_tle, second_tle):
    name1, a1, a2 = iss_tle
    _, b1, b2 = second_tle
    path = write_file(tmp_path / "mixed.tle", f"{name1}\n{a1}\n{a2}\n{b1}\n{b2}\n")

    records, errors = read_all(path)

    assert [r[0] for r in records] == [name1, None]
    assert errors == []


def test_blank_lines_and_windows_line_endings(tmp_path, iss_tle):
    name, line1, line2 = iss_tle
    path = tmp_path / "crlf.tle"
    path.write_bytes(f"\r\n{name}\r\n{line1}\r\n\r\n{line2}\r\n\r\n".encode())

    records, errors = read_all(path)

    assert records == [(name, line1, line2)]
    assert errors == []


def test_line2_without_line1_is_dropped_and_reported(tmp_path, iss_tle):
    _, _, line2 = iss_tle
    path = write_file(tmp_path / "bad.tle", f"{line2}\n")

    records, errors = read_all(path)

    assert records == []
    assert len(errors) == 1
    assert "[ingestion]" in errors[0]


def test_one_malformed_record_does_not_stop_the_file(tmp_path, iss_tle, second_tle):
    """Middle record has no line 2: the two good records must survive."""
    name1, a1, a2 = iss_tle
    name2, b1, b2 = second_tle
    text = (
        f"{name1}\n{a1}\n{a2}\n"
        f"BROKEN\n{b1}\n"  # line 1 with no line 2
        f"{name2}\n{b1}\n{b2}\n"
    )
    path = write_file(tmp_path / "broken.tle", text)

    records, errors = read_all(path)

    assert records == [(name1, a1, a2), (name2, b1, b2)]
    assert len(errors) == 1
    assert "[ingestion]" in errors[0]


def test_name_is_not_inherited_by_the_next_record(tmp_path, iss_tle, second_tle):
    """A dropped record's name must not attach to the following record."""
    _, a1, _ = iss_tle
    _, b1, b2 = second_tle
    path = write_file(tmp_path / "names.tle", f"DROPPED NAME\n{a1}\n{b1}\n{b2}\n")

    records, errors = read_all(path)

    assert records == [(None, b1, b2)]
    assert len(errors) == 1


def test_file_ending_after_line1_is_reported(tmp_path, iss_tle):
    _, line1, _ = iss_tle
    path = write_file(tmp_path / "cut.tle", f"{line1}\n")

    records, errors = read_all(path)

    assert records == []
    assert len(errors) == 1


def test_file_ending_with_orphan_name_is_reported(tmp_path, iss_tle):
    name, line1, line2 = iss_tle
    path = write_file(tmp_path / "orphan.tle", f"{name}\n{line1}\n{line2}\nLONELY NAME\n")

    records, errors = read_all(path)

    assert len(records) == 1
    assert len(errors) == 1
    assert "LONELY NAME" in errors[0]


def test_two_names_in_a_row_reports_the_first(tmp_path, iss_tle):
    name, line1, line2 = iss_tle
    path = write_file(tmp_path / "names.tle", f"FIRST\n{name}\n{line1}\n{line2}\n")

    records, errors = read_all(path)

    assert records == [(name, line1, line2)]
    assert len(errors) == 1
    assert "FIRST" in errors[0]


def test_text_between_line1_and_line2_drops_the_record(tmp_path, iss_tle):
    _, line1, line2 = iss_tle
    path = write_file(tmp_path / "between.tle", f"{line1}\nSOME TEXT\n{line2}\n")

    records, errors = read_all(path)

    assert records == []
    assert errors  # at least one problem reported


def test_empty_file_gives_nothing(tmp_path):
    records, errors = read_all(write_file(tmp_path / "empty.tle", ""))

    assert records == []
    assert errors == []


def test_missing_file_raises_when_iterated(tmp_path):
    # read_tle_file is a generator: nothing runs until we iterate over it.
    generator = read_tle_file(tmp_path / "nope.tle", [])

    with pytest.raises(FileNotFoundError):
        list(generator)


def test_find_tle_files_sorted_and_filtered(tmp_path):
    for filename in ["b.tle", "a.tle", "notes.md", "data.csv"]:
        (tmp_path / filename).write_text("x")

    found = find_tle_files(tmp_path)

    assert [path.name for path in found[:2]] == ["a.tle", "b.tle"]
    assert all(path.suffix not in {".md", ".csv"} for path in found)