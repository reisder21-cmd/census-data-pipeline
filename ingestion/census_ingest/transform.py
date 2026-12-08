"""Turn raw Census API rows into clean, typed records."""

# From docs/api-exploration.md: Census "annotation values" that mean "no data"
ANNOTATION_CODES = frozenset(
    {
        -666666666,
        -222222222,
        -555555555,
        -888888888,
        -999999999,
        -777777777,
        -333333333,
    }
)

ID_COLUMNS = ("state", "county")


class TransformError(Exception):
    """Raised when the API response doesn't have the shape we expect."""


def to_number(value: str | None) -> int | None:
    """'72481' -> 72481. Annotation codes and empty values -> None. Garbage -> error."""
    if not value:
        return None

    try:
        number = int(value)
    except ValueError:
        raise TransformError(f"Expected a number, got {value!r}") from None

    if number in ANNOTATION_CODES:
        return None
    return number


def is_measure(column: str) -> bool:
    """Census estimate/MOE columns end in E or M, e.g. B19013_001E."""
    return column.endswith(("E", "M")) and "_" in column


def rows_to_records(rows: list[list[str]], vintage: int) -> list[dict]:
    """Convert API rows (header first) into one clean dict per geography."""
    if not rows:
        raise TransformError("API returned no rows")

    header, *data = rows

    for column in ID_COLUMNS:
        if column not in header:
            raise TransformError(f"Missing column {column!r} in API header: {header}")

    records = []
    for row in data:
        raw = dict(zip(header, row, strict=True))  # pairs each header name with its value

        record = {
            "geoid": raw["state"] + raw["county"],
            "vintage": vintage,
        }

        for column, value in raw.items():
            if is_measure(column):
                record[column] = to_number(value)
            else:
                record[column] = value
        records.append(record)

    return records
