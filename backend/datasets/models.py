import uuid

from django.db import models


class Dataset(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.UUIDField(null=True, db_index=True, editable=False)
    original_filename = models.CharField(max_length=255)
    file_size = models.PositiveIntegerField()
    latest_version = models.ForeignKey(
        "DatasetVersion", null=True, on_delete=models.SET_NULL, related_name="+"
    )
    created_at = models.DateTimeField(auto_now_add=True)


class DatasetVersion(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    dataset = models.ForeignKey(
        Dataset, on_delete=models.CASCADE, related_name="versions"
    )
    parent = models.ForeignKey("self", null=True, on_delete=models.PROTECT)
    number = models.PositiveIntegerField(default=0)
    storage_name = models.CharField(max_length=100, unique=True)
    sha256 = models.CharField(max_length=64)
    profile = models.JSONField(default=dict)
    findings = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["dataset", "number"], name="unique_dataset_version"
            )
        ]


class CleaningOperation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    dataset = models.ForeignKey(
        Dataset, on_delete=models.CASCADE, related_name="operations"
    )
    source_version = models.ForeignKey(
        DatasetVersion, on_delete=models.PROTECT, related_name="operations_from"
    )
    output_version = models.OneToOneField(
        DatasetVersion, on_delete=models.PROTECT, related_name="operation"
    )
    operation = models.CharField(max_length=50)
    column = models.CharField(max_length=65536, null=True)
    parameters = models.JSONField(default=dict)
    affected_rows = models.PositiveIntegerField()
    result = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)


class StoredFile(models.Model):
    name = models.CharField(primary_key=True, max_length=100)
    content = models.BinaryField()
    size = models.PositiveIntegerField()


class StorageBudget(models.Model):
    id = models.PositiveSmallIntegerField(primary_key=True, default=1)


class RateBucket(models.Model):
    key = models.CharField(primary_key=True, max_length=64)
    count = models.PositiveIntegerField(default=0)
    expires_at = models.DateTimeField(db_index=True)
