"""Explainable fixed rules; no external AI or automatic transformations."""


def recommend(findings: list[dict], profile: dict) -> list[dict]:
    columns = {c["name"]: c for c in profile["columns"]}
    recommendations = []
    for issue in findings:
        kind, column = issue["issue_type"], issue["column"]
        options = []
        if kind == "missing_values":
            summary = columns[column]
            if summary["type"] == "numeric":
                options.append(
                    (
                        "fill_numeric_median",
                        "Fill missing values with the median",
                        {},
                        "The median is less sensitive to extreme observations than the mean.",
                        "Observed finite numeric values represent the missing observations.",
                        "Imputation can distort distributions, reduce variance and introduce bias.",
                    )
                )
            elif summary["type"] not in ("mixed", "empty", "date-like"):
                options.append(
                    (
                        "fill_mode",
                        "Fill missing values with the most frequent value",
                        {},
                        "The most frequent observed category provides a simple baseline.",
                        "The most common category is suitable for missing records.",
                        "May exaggerate the dominant category; ties use the first observed value.",
                    )
                )
            if summary["type"] in ("text", "mixed", "empty"):
                options.append(
                    (
                        "fill_category",
                        "Use an explicit missing category",
                        {"value": "Missing"},
                        "An explicit category makes missingness visible.",
                        "A text category is appropriate for this column.",
                        "The label may already exist or change how downstream tools infer the type.",
                    )
                )
        elif kind == "duplicate_rows":
            options.append(
                (
                    "remove_exact_duplicates",
                    "Remove exact duplicate rows",
                    {},
                    "Keeping the first occurrence removes only raw-string exact repeats.",
                    "Repeated identical observations are accidental rather than meaningful events.",
                    "Legitimate repeated observations could be lost. Review the preview first.",
                )
            )
        elif kind == "type_inconsistency":
            options.append(
                (
                    "convert_numeric",
                    "Review numeric conversion",
                    {"invalid_to_missing": True},
                    "A consistent numeric representation can simplify subsequent analysis.",
                    "The column is intended to be numeric, rather than an identifier or category.",
                    "Invalid non-missing values become empty; formatting and leading zeros change.",
                )
            )
        if not options:
            options.append(
                (
                    "review",
                    "Investigate in context",
                    {},
                    "The finding is a heuristic and needs domain knowledge.",
                    "You can evaluate the field against its intended use.",
                    "No automatic correction can be inferred safely from this finding.",
                )
            )
        for operation, label, parameters, reason, assumptions, risk in options:
            recommendations.append(
                {
                    "issue_reference": issue["id"],
                    "operation": operation,
                    "column": column,
                    "parameters": parameters,
                    "label": label,
                    "explanation": issue["explanation"],
                    "reason": reason,
                    "assumptions": assumptions,
                    "risk": risk,
                    "expected_impact": (
                        "No data change; investigate manually."
                        if operation == "review"
                        else (
                            "All rows are checked; numeric formatting and invalid/missing tokens may change. The preview calculates the exact impact."
                            if operation == "convert_numeric"
                            else f'Up to {issue["count"]} flagged rows may be affected; the preview calculates the exact impact.'
                        )
                    ),
                    "requires_preview": operation != "review",
                }
            )
    return recommendations
