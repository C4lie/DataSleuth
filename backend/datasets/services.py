from django.conf import settings
from django.db import transaction
from engine.validators import DataError, parse_csv
from engine.profiler import profile_dataset
from engine.detectors import detect_issues
from .models import Dataset, DatasetVersion
from .storage import save_bytes, private_path


def metadata(dataset: Dataset) -> dict:
    return {
        "id": str(dataset.id),
        "original_filename": dataset.original_filename,
        "file_size": dataset.file_size,
        "source_version": str(dataset.latest_version_id),
        "created_at": dataset.created_at.isoformat(),
        "status": "ready",
    }


def upload(file) -> Dataset:
    if file.size > settings.MAX_UPLOAD_BYTES:
        raise DataError(
            f"File exceeds the configured {settings.MAX_UPLOAD_BYTES:,}-byte limit."
        )
    data = file.read(settings.MAX_UPLOAD_BYTES + 1)
    frame = parse_csv(
        data,
        file.name,
        settings.MAX_UPLOAD_BYTES,
        settings.MAX_ROWS,
        settings.MAX_COLUMNS,
        settings.MAX_CELLS,
    )
    name, digest = save_bytes(data, original=True)
    try:
        with transaction.atomic():
            dataset = Dataset.objects.create(
                original_filename=file.name, file_size=len(data)
            )
            version = DatasetVersion.objects.create(
                dataset=dataset,
                storage_name=name,
                sha256=digest,
                profile=profile_dataset(frame),
                findings=detect_issues(frame),
            )
            dataset.latest_version = version
            dataset.save(update_fields=["latest_version"])
        return dataset
    except Exception:
        # Remove only this operation's generated file if metadata persistence fails.
        private_path(name).unlink(missing_ok=True)
        raise
