import hashlib
import re
import uuid
from pathlib import Path

from django.conf import settings
from django.db import transaction
from django.db.models import Sum

from engine.validators import DataError

from .models import StorageBudget, StoredFile


def lock_storage() -> None:
    if settings.FILE_STORAGE == "database":
        StorageBudget.objects.select_for_update().get(id=1)


def discard_file(name: str) -> None:
    if settings.FILE_STORAGE == "filesystem":
        private_path(name).unlink(missing_ok=True)


def private_path(name: str) -> Path:
    if not re.fullmatch(r"(originals|outputs)/[a-f0-9]{32}\.csv", name):
        raise DataError("Invalid stored file identifier.")
    root = settings.PRIVATE_STORAGE.resolve()
    path = (root / name).resolve()
    if not path.is_relative_to(root):
        raise DataError("Invalid stored file identifier.")
    return path


def save_bytes(data: bytes, original: bool = False) -> tuple[str, str]:
    name = f'{"originals" if original else "outputs"}/{uuid.uuid4().hex}.csv'
    if settings.FILE_STORAGE == "database":
        with transaction.atomic():
            lock_storage()
            total = StoredFile.objects.aggregate(total=Sum("size"))["total"] or 0
            if total + len(data) > settings.MAX_STORAGE_BYTES:
                raise DataError(
                    "The demo storage is full. Please try again after older uploads expire."
                )
            StoredFile.objects.create(name=name, content=data, size=len(data))
        return name, hashlib.sha256(data).hexdigest()
    path = private_path(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        handle.write(data)
    return name, hashlib.sha256(data).hexdigest()


def read_bytes(version) -> bytes:
    try:
        if settings.FILE_STORAGE == "database":
            data = bytes(
                StoredFile.objects.only("content")
                .get(name=version.storage_name)
                .content
            )
        else:
            data = private_path(version.storage_name).read_bytes()
    except (FileNotFoundError, StoredFile.DoesNotExist) as exc:
        raise DataError("The stored file is missing. Upload it again.") from exc
    if hashlib.sha256(data).hexdigest() != version.sha256:
        raise DataError("Stored file integrity check failed. Upload the source again.")
    return data
