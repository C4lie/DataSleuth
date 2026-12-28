import hashlib

from django.conf import settings
from django.core import signing
from django.db import IntegrityError, OperationalError, transaction
from rest_framework.exceptions import APIException

from engine.cleaner import clean, csv_bytes
from engine.detectors import detect_issues
from engine.profiler import profile_dataset
from engine.validators import DataError, parse_csv
from reports.exporter import validate_export_size

from .models import CleaningOperation, Dataset, DatasetVersion
from .storage import discard_file, lock_storage, read_bytes, save_bytes


class Conflict(APIException):
    status_code = 409
    default_detail = (
        "The source version changed. Refresh and preview the operation again."
    )


class DatabaseUnavailable(APIException):
    status_code = 503
    default_detail = "The database is busy or unavailable. Please retry shortly."


def source_frame(version):
    return parse_csv(
        read_bytes(version),
        "version.csv",
        settings.MAX_OUTPUT_BYTES,
        settings.MAX_ROWS,
        settings.MAX_COLUMNS,
        settings.MAX_CELLS,
    )


def bounded_output(frame):
    data = csv_bytes(frame)
    if len(data) > settings.MAX_OUTPUT_BYTES:
        raise DataError(
            "The cleaned output would exceed the configured output-size limit. Try a shorter category label."
        )
    if settings.PUBLIC_MODE:
        validate_export_size(frame, settings.MAX_DOWNLOAD_BYTES)
    return data


def payload(dataset, version, data, output_hash):
    return {
        "dataset": str(dataset.id),
        "version": str(version.id),
        "source_hash": version.sha256,
        "operation": data["operation"],
        "column": data["column"],
        "parameters": data["parameters"],
        "output_hash": output_hash,
    }


def preview(dataset, data) -> dict:
    version = dataset.latest_version
    if data["source_version"] != version.id:
        raise Conflict()
    result = clean(
        source_frame(version), data["operation"], data["column"], data["parameters"]
    )
    digest = hashlib.sha256(bounded_output(result.frame)).hexdigest()
    token = signing.dumps(
        payload(dataset, version, data, digest), salt="clean-preview", compress=True
    )
    return {
        **result.impact,
        "source_version": str(version.id),
        "preview_token": token,
        "expires_in_seconds": 900,
        "operation": data["operation"],
        "column": data["column"],
    }


def apply(dataset, data) -> DatasetVersion:
    if data.get("confirmed") is not True or not data.get("preview_token"):
        raise DataError("A valid preview and explicit confirmation are required.")
    try:
        signed = signing.loads(data["preview_token"], salt="clean-preview", max_age=900)
    except signing.BadSignature as exc:
        raise DataError(
            "Preview is invalid or expired. Preview the operation again."
        ) from exc
    name = None
    try:
        with transaction.atomic():
            lock_storage()
            current = Dataset.objects.select_for_update().get(id=dataset.id)
            version = current.latest_version
            if data["source_version"] != version.id:
                raise Conflict()
            if version.number >= settings.MAX_VERSIONS:
                raise DataError(
                    "This dataset reached its version limit. Export and start a new dataset."
                )
            frame = source_frame(version)
            result = clean(frame, data["operation"], data["column"], data["parameters"])
            output_bytes = bounded_output(result.frame)
            output_hash = hashlib.sha256(output_bytes).hexdigest()
            if signed != payload(current, version, data, output_hash):
                raise DataError(
                    "Preview does not match this dataset, operation or parameters."
                )
            if result.impact["affected_rows"] == 0:
                raise DataError(
                    "This operation changes no values. Choose a different operation."
                )
            name, digest = save_bytes(output_bytes)
            output = DatasetVersion.objects.create(
                dataset=current,
                parent=version,
                number=version.number + 1,
                storage_name=name,
                sha256=digest,
                profile=profile_dataset(result.frame),
                findings=detect_issues(result.frame),
            )
            # Keep the version check atomic on SQLite.
            changed = Dataset.objects.filter(
                id=current.id, latest_version=version
            ).update(latest_version=output)
            if changed != 1:
                raise Conflict()
            CleaningOperation.objects.create(
                dataset=current,
                source_version=version,
                output_version=output,
                operation=data["operation"],
                column=data["column"],
                parameters=data["parameters"],
                affected_rows=result.impact["affected_rows"],
                result={
                    key: value
                    for key, value in result.impact.items()
                    if key != "sample_changes"
                },
            )
        return output
    except IntegrityError as exc:
        if name:
            discard_file(name)
        raise Conflict() from exc
    except OperationalError as exc:
        if name:
            discard_file(name)
        raise DatabaseUnavailable() from exc
    except Exception:
        if name:
            discard_file(name)
        raise
