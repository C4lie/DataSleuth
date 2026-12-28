from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from .models import Dataset, StoredFile
from .storage import discard_file, lock_storage


def purge_expired() -> int:
    cutoff = timezone.now() - timedelta(seconds=settings.DATASET_TTL_SECONDS)
    removed = 0
    with transaction.atomic():
        lock_storage()
        datasets = Dataset.objects.select_for_update().filter(
            owner__isnull=False, created_at__lte=cutoff
        )
        for dataset in datasets:
            names = list(dataset.versions.values_list("storage_name", flat=True))
            dataset.operations.all().delete()
            dataset.latest_version = None
            dataset.save(update_fields=["latest_version"])
            for version in dataset.versions.order_by("-number"):
                version.delete()
            dataset.delete()
            if settings.FILE_STORAGE == "database":
                StoredFile.objects.filter(name__in=names).delete()
            else:
                transaction.on_commit(
                    lambda names=names: [discard_file(name) for name in names]
                )
            removed += 1
    return removed
