"""Spreadsheet-safe CSV generation; internal versions retain exact raw strings."""
from engine.cleaner import csv_bytes
import pandas as pd


def dangerous(value: str) -> bool:
    stripped = value.lstrip('\ufeff \t\r\n')
    return value.startswith(('\t', '\r', '\n')) or stripped.startswith(('=', '+', '-', '@'))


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
    return csv_bytes(output), count
