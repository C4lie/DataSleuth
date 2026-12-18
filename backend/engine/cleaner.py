"""Single-operation transformations on copies with explicit validated inputs."""

from dataclasses import dataclass
from decimal import Decimal
import pandas as pd
from .validators import DataError, missing_mask
from .profiler import numeric_values, sample_rows

OPERATIONS = (
    "fill_numeric_median",
    "fill_mode",
    "fill_category",
    "remove_exact_duplicates",
    "convert_numeric",
)


@dataclass
class CleaningResult:
    frame: pd.DataFrame
    impact: dict


def validate_operation(
    frame: pd.DataFrame, operation: str, column: str | None, parameters: dict
) -> None:
    if operation not in OPERATIONS:
        raise DataError("Unknown cleaning operation.")
    if not isinstance(parameters, dict):
        raise DataError("Parameters must be an object.")
    if operation == "remove_exact_duplicates":
        if column is not None or parameters:
            raise DataError("Exact duplicate removal takes no column or parameters.")
        return
    if column not in frame.columns:
        raise DataError("Select a valid target column.")
    if operation == "fill_category":
        if set(parameters) != {"value"} or not isinstance(parameters["value"], str):
            raise DataError("An explicit text category value is required.")
        value = parameters["value"]
        if (
            not value.strip()
            or len(value) > 120
            or missing_mask(pd.Series([value])).iloc[0]
            or any(ord(c) < 32 for c in value)
        ):
            raise DataError(
                "Use a non-missing category of 1–120 characters without control characters."
            )
    elif operation == "convert_numeric":
        if parameters != {"invalid_to_missing": True} or not isinstance(
            parameters.get("invalid_to_missing"), bool
        ):
            raise DataError(
                "Numeric conversion requires invalid_to_missing=true and a reviewed preview."
            )
    elif parameters:
        raise DataError("This operation takes no parameters.")


def number_text(value: float) -> str:
    value = float(value)
    return str(int(value)) if value.is_integer() and abs(value) < 1e16 else repr(value)


def clean(
    frame: pd.DataFrame, operation: str, column: str | None, parameters: dict
) -> CleaningResult:
    validate_operation(frame, operation, column, parameters)
    output = frame.copy(deep=True)
    before_missing = int(frame.apply(missing_mask).to_numpy().sum())
    if operation == "remove_exact_duplicates":
        changed = frame.duplicated()
        output = frame.loc[~changed].copy()
    else:
        series = frame[column]
        missing = missing_mask(series)
        if operation == "fill_numeric_median":
            numbers = numeric_values(series)
            if numbers.notna().sum() != (~missing).sum() or numbers.dropna().empty:
                raise DataError(
                    "Median filling requires a numeric column with observed finite values."
                )
            scale = max(float(numbers.abs().max()), 1.0)
            median = float((numbers / scale).median() * scale)
            output.loc[missing, column] = number_text(median)
        elif operation == "fill_mode":
            present = series[~missing]
            if present.empty:
                raise DataError("Mode filling requires at least one observed value.")
            counts = present.value_counts(sort=False)
            top_count = counts.max()
            mode = next(value for value in present if counts[value] == top_count)
            output.loc[missing, column] = mode
        elif operation == "fill_category":
            output.loc[missing, column] = parameters["value"]
        elif operation == "convert_numeric":
            numbers = numeric_values(series)
            # Normalize raw decimal strings, avoiding binary-float rounding of large integers.
            output[column] = pd.Series(
                [
                    (
                        ""
                        if pd.isna(numbers.loc[index])
                        else str(Decimal(str(value).strip()))
                    )
                    for index, value in series.items()
                ],
                index=series.index,
            )
        changed = (frame[column] != output[column]).fillna(False)
    changed_indices = frame.index[changed][:5]
    changes = []
    for index in changed_indices:
        changes.append(
            {
                "data_row_number": int(index) + 1,
                "before": sample_rows(frame.loc[[index]], 1)[0],
                "after": (
                    sample_rows(output.loc[[index]], 1)[0]
                    if index in output.index
                    else None
                ),
            }
        )
    after_missing = int(output.apply(missing_mask).to_numpy().sum())
    return CleaningResult(
        output.reset_index(drop=True),
        {
            "rows_before": len(frame),
            "rows_after": len(output),
            "affected_rows": int(changed.sum()),
            "null_count_before": before_missing,
            "null_count_after": after_missing,
            "sample_changes": changes,
            "sample_limit": 5,
            "note": "Missing counts use the documented token rules. Samples are bounded and cells truncated to 120 characters.",
        },
    )


def csv_bytes(frame: pd.DataFrame) -> bytes:
    return frame.to_csv(index=False, lineterminator="\n").encode("utf-8")
