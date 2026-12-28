import csv

import pandas as pd

from engine.validators import DataError


def dangerous(value: str) -> bool:
    first = next(
        (char for char in value if not char.isspace() and char not in "\ufeff\u200b"),
        "",
    )
    return (
        value.startswith(("\t", "\r", "\n")) or bool(first) and first in "=+-@＝＋－＠"
    )


def safe_csv(frame: pd.DataFrame) -> tuple[bytes, int]:
    count = 0

    def escape(value):
        nonlocal count
        value = str(value)
        if dangerous(value):
            count += 1
            return "'" + value
        return value

    output = frame.map(escape)
    output.columns = [escape(str(name)) for name in frame.columns]
    return (
        output.to_csv(index=False, lineterminator="\n", quoting=csv.QUOTE_ALL).encode(
            "utf-8"
        ),
        count,
    )


def validate_export_size(frame: pd.DataFrame, maximum: int) -> None:
    if len(safe_csv(frame)[0]) > maximum:
        raise DataError(
            "The spreadsheet-safe CSV exceeds the hosted download limit. Use a smaller dataset locally."
        )
