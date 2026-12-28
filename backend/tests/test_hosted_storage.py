from datetime import timedelta
from unittest.mock import patch

from django.db import IntegrityError, OperationalError
from django.test import override_settings
from django.utils import timezone

from datasets.models import Dataset, StoredFile
from datasets.retention import purge_expired
from tests.test_public_access import PublicAccessTests


@override_settings(FILE_STORAGE="database", PUBLIC_MODE=True)
class HostedStorageTests(PublicAccessTests):
    def test_safe_export_limit_is_checked_before_persistence(self):
        client, csrf = self.visitor()
        with override_settings(MAX_DOWNLOAD_BYTES=1):
            self.assertEqual(self.upload(client, csrf).status_code, 400)
        self.assertEqual(StoredFile.objects.count(), 0)

    def test_unavailable_database_returns_private_safe_error(self):
        with patch(
            "datasets.middleware.check_request",
            side_effect=OperationalError("private connection detail"),
        ):
            response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response["Cache-Control"], "no-store")
        self.assertNotIn("private connection detail", response.content.decode())

    def test_quota_and_failed_upload_leave_no_files(self):
        client, csrf = self.visitor()
        with override_settings(MAX_STORAGE_BYTES=1):
            self.assertEqual(self.upload(client, csrf).status_code, 400)
        self.assertEqual(StoredFile.objects.count(), 0)
        with patch(
            "datasets.services.DatasetVersion.objects.create",
            side_effect=IntegrityError,
        ):
            self.assertEqual(self.upload(client, csrf).status_code, 500)
        self.assertEqual(StoredFile.objects.count(), 0)
        self.assertEqual(Dataset.objects.count(), 0)

    def test_visitor_capacity_and_expiry_purge(self):
        client, csrf = self.visitor()
        for _ in range(3):
            self.assertEqual(self.upload(client, csrf).status_code, 201)
        self.assertEqual(self.upload(client, csrf).status_code, 400)
        self.assertEqual(StoredFile.objects.count(), 3)
        Dataset.objects.update(created_at=timezone.now() - timedelta(days=2))
        self.assertEqual(purge_expired(), 3)
        self.assertEqual(StoredFile.objects.count(), 0)
        self.assertEqual(self.upload(client, csrf).status_code, 201)

    def test_global_capacity(self):
        client, csrf = self.visitor()
        with override_settings(MAX_PUBLIC_DATASETS=0):
            self.assertEqual(self.upload(client, csrf).status_code, 400)

    def test_rate_limits_and_maintenance_authorization(self):
        with override_settings(PUBLIC_REQUESTS_PER_MINUTE=1):
            self.assertEqual(self.client.get("/api/health/").status_code, 200)
            limited = self.client.get("/api/health/")
            self.assertEqual(limited.status_code, 429)
            self.assertIn("Retry-After", limited)
        with override_settings(CRON_SECRET="only-for-this-test"):
            self.assertEqual(self.client.get("/api/maintenance/").status_code, 404)
            self.assertEqual(
                self.client.get(
                    "/api/maintenance/", HTTP_AUTHORIZATION="Bearer only-for-this-test"
                ).status_code,
                200,
            )
