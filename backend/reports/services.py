from datasets.models import CleaningOperation


def operation_log(dataset) -> dict:
    version = dataset.latest_version
    operations = []
    for op in CleaningOperation.objects.filter(
        dataset=dataset, output_version__number__lte=version.number
    ).order_by("created_at", "id"):
        operations.append(
            {
                "id": str(op.id),
                "source_dataset_id": str(dataset.id),
                "source_version": str(op.source_version_id),
                "output_version": str(op.output_version_id),
                "operation": op.operation,
                "column": op.column,
                "parameters": op.parameters,
                "timestamp": op.created_at.isoformat(),
                "affected_rows": op.affected_rows,
                "result": op.result,
                "summary": f'{op.operation.replace("_", " ")} affected {op.affected_rows} rows.',
            }
        )
    return {
        "dataset_id": str(dataset.id),
        "source_version": str(version.id),
        "operations": operations,
        "versions": [
            {
                "id": str(v.id),
                "number": v.number,
                "parent": str(v.parent_id) if v.parent_id else None,
                "sha256": v.sha256,
                "created_at": v.created_at.isoformat(),
                "row_count": v.profile.get("row_count"),
            }
            for v in dataset.versions.filter(number__lte=version.number).order_by(
                "number"
            )
        ],
    }


def summary_report(dataset) -> dict:
    version = dataset.latest_version
    return {
        "dataset_id": str(dataset.id),
        "source_version": str(version.id),
        "original_filename": dataset.original_filename,
        "summary": f'{version.profile["row_count"]} rows, {version.profile["column_count"]} columns, {len(version.findings)} findings for review.',
        "profile": {k: v for k, v in version.profile.items() if k != "preview"},
        "findings": version.findings,
        "history": operation_log(dataset),
        "limitations": "Findings are heuristics. No universal cleanliness or ML readiness is implied. CSV does not retain spreadsheet formatting or type metadata.",
    }
