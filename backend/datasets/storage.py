"""Private generated names only; no public media URLs."""

import hashlib
import re
import uuid
from pathlib import Path
from django.conf import settings
from engine.validators import DataError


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
    path = private_path(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        handle.write(data)
    return name, hashlib.sha256(data).hexdigest()


def read_bytes(version) -> bytes:
    try:
        data = private_path(version.storage_name).read_bytes()
    except FileNotFoundError as exc:
        raise DataError("The stored file is missing. Upload it again.") from exc
    if hashlib.sha256(data).hexdigest() != version.sha256:
        raise DataError("Stored file integrity check failed. Upload the source again.")
    return data
