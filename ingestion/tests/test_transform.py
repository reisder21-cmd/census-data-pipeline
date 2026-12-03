"""Tests for census_ingest.transform."""

import pytest

from census_ingest.transform import TransformError, is_measure, rows_to_records, to_number


# ---------- to_number ----------

@pytest.mark.parametrize(
    "value, expected",
    [
        ("72481", 72481),        # normal number
        ("-666666666", None),    # annotation code -> null
        ("", None),             # an empty string -> None
        (None, None),            # None -> None
        ("0", 0),                 # "0" -> 0   (why test zero? Hint: what does `if not value:` do with 0?)
    ],
)
def test_to_number_converts_and_nulls(value, expected):
    assert to_number(value) == expected


def test_to_number_rejects_garbage():
    with pytest.raises(TransformError):
        to_number("abc")


# ---------- is_measure ----------

@pytest.mark.parametrize(
    "column, expected",
    [
        ("B19013_001E", True),
        ("B19013_001M", True),    # a margin-of-error column
        ("NAME", False),          # (the reason for the "_" check)
        ("state", False),                        #"state" -> False
    ],
)
def test_is_measure(column, expected):
    assert is_measure(column) is expected


# ---------- rows_to_records ----------

SAMPLE_ROWS = [
    ["NAME", "B19013_001E", "state", "county"],
    ["Autauga County, Alabama", "72481", "01", "001"],
    ["Kalawao County, Hawaii", "-666666666", "15", "005"],
]


def test_rows_to_records_builds_clean_records():
    records = rows_to_records(SAMPLE_ROWS, 2024)

    assert len(records) == 2
    assert records[0]["geoid"] == "01001"
    assert records[0]["B19013_001E"] == 72481
    assert records[1]["B19013_001E"] is None
    assert records[0]["vintage"] == 2024


def test_rows_to_records_requires_id_columns():
    rows_missing_county = [
        ["NAME", "B19013_001E", "state"],
        ["Autauga County, Alabama", "72481", "01"],
    ]
    with pytest.raises(TransformError):
        rows_to_records(rows_missing_county, 2024)


def test_rows_to_records_rejects_short_rows():
    rows_with_short_row = [
        ["NAME", "B19013_001E", "state", "county"],
        ["Autauga County, Alabama", "72481", "01"],   # one value missing
    ]
    with pytest.raises(ValueError):
        rows_to_records(rows_with_short_row, 2024)