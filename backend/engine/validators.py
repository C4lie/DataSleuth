"""Strict CSV parsing without implicit value conversion or code execution."""

import csv
import io
from pathlib import PurePath

import pandas as pd

csv.field_size_limit(65536)
MISSING_TOKENS = frozenset({"", "na", "n/a", "null", "none", "nan"})


class DataError(ValueError):
    """An expected actionable error suitable for display to the user."""


def parse_csv(
    data: bytes,
    filename: str,
    max_bytes: int = 20971520,
    max_rows: int = 100000,
    max_columns: int = 200,
    max_cells: int = 1000000,
) -> pd.DataFrame:
    if (
        "/" in filename
        or "\\" in filename
        or PurePath(filename).suffix.lower() != ".csv"
    ):
        raise DataError("Choose a CSV file with a plain .csv filename.")
    if len(data) > max_bytes:
        raise DataError(f"File exceeds the configured {max_bytes:,}-byte limit.")
    if not data:
        raise DataError(
            "The file is empty. Include a header and at least one data row."
        )
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise DataError("Encoding is unsupported. Re-export the CSV as UTF-8.") from exc
    if any(ord(char) < 32 and char not in "\t\r\n" for char in text):
        raise DataError("The file contains binary or unsupported control characters.")
    if (
        text.lstrip()
        .lower()
        .startswith(("<!doctype", "<html", "<?xml", "<script", "pk\x03"))
    ):
        raise DataError("The content does not appear to be CSV text.")
    try:
        reader = csv.reader(io.StringIO(text, newline=""), strict=True)
        headers = next(reader, None)
        if not headers or any(not h.strip() for h in headers):
            raise DataError("Provide a non-empty name for every header column.")
        if any(len(h) > 120 for h in headers):
            raise DataError("Column names must be 120 characters or fewer.")
        if len(headers) > max_columns:
            raise DataError(f"Too many columns. Limit: {max_columns}.")
        if len(set(headers)) != len(headers):
            raise DataError("Header names must be unique.")
        if len(headers) == 1 and any(c in headers[0] for c in ";\t|"):
            raise DataError(
                "Use comma-separated CSV, rather than a semicolon, tab or pipe delimiter."
            )
        if all(_is_number(h) for h in headers):
            raise DataError(
                "A named header row is required; numeric-only headers are ambiguous."
            )
        rows = []
        for row in reader:
            if len(row) != len(headers):
                raise DataError(
                    f"Malformed CSV near record {len(rows) + 2}: inconsistent column count."
                )
            if len(rows) >= max_rows:
                raise DataError(f"Too many rows. Limit: {max_rows:,}.")
            if (len(rows) + 1) * len(headers) > max_cells:
                raise DataError(
                    f"Too many data cells. Limit: {max_cells:,}. Try fewer rows or columns."
                )
            rows.append(row)
    except csv.Error as exc:
        raise DataError(
            "Malformed CSV: check quotes and cell lengths (maximum 65,536 characters)."
        ) from exc
    if not rows:
        raise DataError(
            "The CSV contains only a header. Include at least one data row."
        )
    return pd.DataFrame(rows, columns=headers, dtype=str)


def _is_number(value: str) -> bool:
    try:
        float(value)
        return True
    except ValueError:
        return False


def missing_mask(series: pd.Series) -> pd.Series:
    return series.isna() | series.astype(str).str.strip().str.lower().isin(
        MISSING_TOKENS
    )
