"""Deterministic heuristics, not a universal quality judgement."""

import re
import uuid
import pandas as pd
from .profiler import column_profile, numeric_values, finite_number
from .validators import missing_mask


def finding(
    issue_type: str,
    column: str | None,
    count: int,
    rows: int,
    explanation: str,
    evidence: dict,
    severity: str = "medium",
) -> dict:
    return {
        "id": str(uuid.uuid5(uuid.NAMESPACE_URL, f"datasleuth:{issue_type}:{column}")),
        "issue_type": issue_type,
        "column": column,
        "count": count,
        "percentage": round(100 * count / rows, 2) if rows else 0,
        "severity": severity,
        "explanation": explanation,
        "evidence": evidence,
    }


def row_evidence(mask: pd.Series) -> list[int]:
    return [int(i) + 1 for i in mask[mask].index[:5]]


def detect_issues(frame: pd.DataFrame) -> list[dict]:
    results = []
    rows = len(frame)
    duplicates = frame.duplicated()
    if duplicates.any():
        results.append(
            finding(
                "duplicate_rows",
                None,
                int(duplicates.sum()),
                rows,
                "Rows repeat exactly across every column. Repeated observations may still be intentional.",
                {
                    "data_row_numbers": row_evidence(duplicates),
                    "definition": "Excess exact rows after the first occurrence; raw string equality.",
                },
            )
        )
    for name in frame.columns:
        series = frame[name]
        missing = missing_mask(series)
        present = series[~missing]
        summary = column_profile(str(name), series)
        if missing.any():
            results.append(
                finding(
                    "missing_values",
                    name,
                    int(missing.sum()),
                    rows,
                    "Values match the documented missing-token rules. Review whether those tokens are meaningful in your domain.",
                    {"data_row_numbers": row_evidence(missing)},
                )
            )
        if len(present) and present.nunique() == 1:
            results.append(
                finding(
                    "constant_column",
                    name,
                    len(present),
                    rows,
                    "One distinct non-missing value. A constant column can still have business meaning.",
                    {"distinct_non_missing": 1},
                    "low",
                )
            )
        if summary["type"] == "mixed":
            numeric = numeric_values(series)
            invalid = ~missing & numeric.isna()
            results.append(
                finding(
                    "type_inconsistency",
                    name,
                    int(invalid.sum()),
                    rows,
                    "Some non-missing values parse as finite numbers and others do not. Numeric conversion could lose information.",
                    {
                        "numeric_parse_count": summary["numeric_parse_count"],
                        "data_row_numbers": row_evidence(invalid),
                        "examples": [str(v)[:120] for v in series[invalid].head(3)],
                    },
                )
            )
        if summary["type"] == "numeric" and len(present) >= 4:
            numeric = numeric_values(series)
            scale = max(float(numeric.abs().max()), 1.0)
            scaled = numeric / scale
            q1, q3 = scaled.quantile(0.25), scaled.quantile(0.75)
            iqr = q3 - q1
            lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
            mask = (scaled < lower) | (scaled > upper)
            if mask.any():
                results.append(
                    finding(
                        "numeric_outlier",
                        name,
                        int(mask.sum()),
                        rows,
                        "Outside the Q1 − 1.5×IQR to Q3 + 1.5×IQR fences. Unusual does not mean incorrect; investigate context.",
                        {
                            "method": "IQR (1.5 fences), at least four finite values; zero-IQR still uses the fences",
                            "lower_bound": finite_number(float(lower) * scale),
                            "upper_bound": finite_number(float(upper) * scale),
                            "data_row_numbers": row_evidence(mask),
                            "examples": [str(v)[:120] for v in series[mask].head(3)],
                        },
                        "low",
                    )
                )
        unique_ratio = present.nunique() / len(present) if len(present) else 0
        id_name = bool(
            re.search(r"(^id$|_id$|uuid|identifier)", str(name), re.IGNORECASE)
        )
        if unique_ratio >= 0.95 and (
            len(present) >= 20 or (id_name and len(present) >= 5)
        ):
            results.append(
                finding(
                    "high_cardinality",
                    name,
                    int(present.nunique()),
                    rows,
                    "Nearly all non-missing values are unique. This may be an identifier or a valid continuous measure; it does not prove leakage.",
                    {"unique_ratio": round(unique_ratio, 4), "id_like_name": id_name},
                    "low",
                )
            )
    return results
