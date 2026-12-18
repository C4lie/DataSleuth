"""Bounded, JSON-safe diagnostics; raw input strings are never replaced."""

import math
import numpy as np
import pandas as pd
from .validators import missing_mask


def finite_number(value) -> float | None:
    value = float(value)
    return value if math.isfinite(value) else None


def numeric_values(series: pd.Series) -> pd.Series:
    converted = pd.to_numeric(series.where(~missing_mask(series)), errors="coerce")
    return converted.where(np.isfinite(converted))


def sample_rows(frame: pd.DataFrame, limit: int = 10) -> list[dict]:
    return [
        {
            str(column): None if pd.isna(value) else str(value)[:120]
            for column, value in row.items()
        }
        for row in frame.head(limit).to_dict("records")
    ]


def column_profile(name: str, series: pd.Series) -> dict:
    missing = missing_mask(series)
    present = series[~missing]
    numeric = numeric_values(series).dropna()
    count = len(series)
    summary = {
        "name": name,
        "type": "empty" if present.empty else "text",
        "missing_count": int(missing.sum()),
        "missing_percentage": round(100 * missing.mean(), 2) if count else 0,
        "unique_count": int(present.nunique()),
        "duplicate_value_count": int(present.duplicated().sum()),
        "numeric_parse_count": len(numeric),
        "non_missing_count": len(present),
        "top_values": [
            {"value": str(v)[:120], "count": int(n)}
            for v, n in present.value_counts().head(5).items()
        ],
    }
    if not present.empty and len(numeric) == len(present):
        summary["type"] = "numeric"
        scale = max(float(numeric.abs().max()), 1.0)
        scaled = numeric / scale
        # Scale first to avoid overflow for valid but extreme finite numbers.
        summary["statistics"] = {
            "min": finite_number(numeric.min()),
            "max": finite_number(numeric.max()),
            "mean": finite_number(float(scaled.mean()) * scale),
            "median": finite_number(float(scaled.median()) * scale),
            "std": (
                finite_number(float(scaled.std(ddof=1)) * scale)
                if len(numeric) > 1
                else None
            ),
            "q25": finite_number(float(scaled.quantile(0.25)) * scale),
            "q75": finite_number(float(scaled.quantile(0.75)) * scale),
        }
        if numeric.min() == numeric.max():
            summary["distribution"] = [
                {
                    "lower": finite_number(numeric.min()),
                    "upper": finite_number(numeric.max()),
                    "count": len(numeric),
                }
            ]
        else:
            counts, edges = np.histogram(scaled.to_numpy(dtype=float), bins=8)
            summary["distribution"] = [
                {
                    "lower": finite_number(float(edges[i]) * scale),
                    "upper": finite_number(float(edges[i + 1]) * scale),
                    "count": int(n),
                }
                for i, n in enumerate(counts)
            ]
    elif len(numeric):
        summary["type"] = "mixed"
    elif not present.empty:
        iso = present.astype(str).str.fullmatch(r"\d{4}-\d{2}-\d{2}(?:[T ].*)?")
        if iso.mean() >= 0.9:
            dates = pd.to_datetime(
                present.where(iso), format="ISO8601", errors="coerce", utc=True
            )
            rate = float(dates.notna().mean())
            if rate >= 0.9:
                summary["type"] = "date-like"
                summary["date_parse_success_rate"] = round(rate, 4)
                summary["date_inference_note"] = (
                    "ISO-style dates only; values are not converted."
                )
    return summary


def profile_dataset(frame: pd.DataFrame) -> dict:
    return {
        "row_count": len(frame),
        "column_count": len(frame.columns),
        "memory_bytes": int(frame.memory_usage(deep=True).sum()),
        "duplicate_row_count": int(frame.duplicated().sum()),
        "columns": [column_profile(str(name), frame[name]) for name in frame.columns],
        "preview": sample_rows(frame),
        "preview_limit": 10,
        "parsing_rules": "UTF-8/BOM, comma delimiter. Missing tokens: empty/whitespace, NA, N/A, null, none, nan (case-insensitive). Raw strings remain unchanged.",
    }
