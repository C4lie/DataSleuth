from django.conf import settings
from django.db import transaction

from engine.detectors import detect_issues
from engine.profiler import profile_dataset
from engine.validators import DataError, parse_csv
from reports.exporter import validate_export_size

from .models import Dataset, DatasetVersion
from .storage import discard_file, lock_storage, save_bytes


def metadata(dataset: Dataset) -> dict:
    return {
        "id": str(dataset.id),
        "original_filename": dataset.original_filename,
        "file_size": dataset.file_size,
        "source_version": str(dataset.latest_version_id),
        "created_at": dataset.created_at.isoformat(),
        "status": "ready",
    }


def upload(file, owner=None) -> Dataset:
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
    if settings.PUBLIC_MODE:
        validate_export_size(frame, settings.MAX_DOWNLOAD_BYTES)
    name = None
    try:
        with transaction.atomic():
            lock_storage()
            if settings.PUBLIC_MODE:
                if Dataset.objects.count() >= settings.MAX_PUBLIC_DATASETS:
                    raise DataError("The demo is at capacity. Please try again later.")
                if (
                    Dataset.objects.filter(owner=owner).count()
                    >= settings.MAX_VISITOR_DATASETS
                ):
                    raise DataError(
                        "This browser reached its three-dataset limit. Export your work and wait for expiry."
                    )
            name, digest = save_bytes(data, original=True)
            dataset = Dataset.objects.create(
                original_filename=file.name, file_size=len(data), owner=owner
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
        # Remove the new file if the transaction fails.
        if name:
            discard_file(name)
        raise
