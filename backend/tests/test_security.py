from unittest.mock import patch
from django.test import SimpleTestCase, override_settings
from engine.validators import parse_csv, DataError
from datasets.storage import private_path
from tests.helpers import WorkflowFixture


class BoundaryTests(SimpleTestCase):
    def test_cell_bounds_and_private_paths(self):
        with self.assertRaises(DataError):
            parse_csv(b"a,b\n1,2\n3,4", "x.csv", max_cells=3)
        for name in [
            "../x.csv",
            "originals/../../x.csv",
            "outputs/x.csv",
            "C:\\private.csv",
        ]:
            with self.assertRaises(DataError):
                private_path(name)

    def test_cross_origin_and_request_size(self):
        response = self.client.post(
            "/api/datasets/upload/", HTTP_ORIGIN="https://untrusted.example"
        )
        self.assertEqual(response.status_code, 403)
        response = self.client.post(
            "/api/datasets/upload/", HTTP_SEC_FETCH_SITE="cross-site"
        )
        self.assertEqual(response.status_code, 403)
        with override_settings(MAX_UPLOAD_BYTES=1):
            response = self.client.generic(
                "POST",
                "/api/datasets/upload/",
                data=b"x" * 66000,
                content_type="application/octet-stream",
            )
            self.assertEqual(response.status_code, 413)

    def test_same_origin_proxy_host_is_accepted(self):
        response = self.client.post(
            "/api/datasets/upload/",
            HTTP_HOST="127.0.0.1:5174",
            HTTP_ORIGIN="http://127.0.0.1:5174",
            HTTP_SEC_FETCH_SITE="same-origin",
        )
        self.assertEqual(
            response.status_code, 400
        )  # Missing file, rather than origin rejection.
        self.assertIn("Select a CSV", response.json()["detail"])


class CleaningSecurityTests(WorkflowFixture):
    def test_expired_preview_and_output_limit(self):
        with patch("django.core.signing.time.time", return_value=100):
            preview = self.post("preview-clean/", self.operation).json()
        response = self.post(
            "clean/",
            {
                **self.operation,
                "preview_token": preview["preview_token"],
                "confirmed": True,
            },
        )
        self.assertEqual(response.status_code, 400)
        with override_settings(MAX_OUTPUT_BYTES=2):
            self.assertEqual(
                self.post("preview-clean/", self.operation).status_code, 400
            )

    def test_integrity_failure_is_safe(self):
        from datasets.models import DatasetVersion

        version = DatasetVersion.objects.get()
        private_path(version.storage_name).write_bytes(b"altered")
        response = self.post("preview-clean/", self.operation)
        self.assertEqual(response.status_code, 400)
        self.assertNotIn(
            str(private_path(version.storage_name)), response.content.decode()
        )
