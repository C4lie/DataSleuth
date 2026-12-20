import csv
import io
import uuid
from pathlib import Path
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import OperationalError
from django.test import SimpleTestCase, override_settings

from datasets.models import DatasetVersion
from engine.detectors import detect_issues
from engine.profiler import profile_dataset
from engine.validators import DataError, parse_csv
from reports.exporter import safe_csv
from tests.helpers import WorkflowFixture

FIXTURES = Path(__file__).parent / "fixtures"


class FixtureTests(SimpleTestCase):
    def test_documented_valid_fixture_suite(self):
        for path in FIXTURES.glob("*.csv"):
            if path.stem in ("empty", "header_only", "malformed"):
                continue
            with self.subTest(fixture=path.name):
                frame = parse_csv(path.read_bytes(), path.name)
                profile_dataset(frame)
                detect_issues(frame)
                exported, _ = safe_csv(frame)
                self.assertEqual(
                    len(list(csv.reader(io.StringIO(exported.decode())))),
                    len(frame) + 1,
                )

    def test_actual_20_mib_boundary(self):
        cap = 20 * 1024 * 1024
        header = b"value\n"
        full_rows, remainder = divmod(cap - len(header), 65536)
        data = (
            header + (b"x" * 65535 + b"\n") * full_rows + b"x" * (remainder - 1) + b"\n"
        )
        self.assertEqual(len(data), cap)
        self.assertEqual(len(parse_csv(data, "boundary.csv")), full_rows + 1)
        with self.assertRaises(DataError):
            parse_csv(data + b"x", "over.csv")

    def test_invalid_fixture_suite(self):
        for name in ("empty", "header_only", "malformed"):
            with self.subTest(name=name), self.assertRaises(DataError):
                parse_csv((FIXTURES / f"{name}.csv").read_bytes(), f"{name}.csv")


class EdgeAPITests(WorkflowFixture):
    def test_database_failure_is_not_reported_as_a_stale_preview(self):
        token = self.post("preview-clean/", self.operation).json()["preview_token"]
        with patch(
            "datasets.cleaning_service.DatasetVersion.objects.create",
            side_effect=OperationalError("database unavailable"),
        ):
            response = self.post(
                "clean/", {**self.operation, "preview_token": token, "confirmed": True}
            )
        self.assertEqual(response.status_code, 503)
        self.assertIn("retry", response.json()["detail"])
        self.assertEqual(DatasetVersion.objects.count(), 1)
        self.assertEqual(len(list(Path(self.directory.name).rglob("*.csv"))), 1)

    def test_preview_bound_to_dataset_and_versions_are_scoped(self):
        token = self.post("preview-clean/", self.operation).json()["preview_token"]
        other = self.client.post(
            "/api/datasets/upload/",
            {"file": SimpleUploadedFile("other.csv", self.original)},
        ).json()
        other_url = f'/api/datasets/{other["id"]}/'
        response = self.client.post(
            other_url + "clean/",
            {
                **self.operation,
                "source_version": other["source_version"],
                "preview_token": token,
                "confirmed": True,
            },
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            self.client.get(
                other_url + f"download/?version={self.source_version}"
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.get(f"/api/datasets/{uuid.uuid4()}/profile/").status_code, 404
        )

    def test_failed_database_write_cleans_only_new_file(self):
        token = self.post("preview-clean/", self.operation).json()["preview_token"]
        with self.assertLogs("datasets.errors", level="ERROR") as logs:
            with patch(
                "datasets.cleaning_service.DatasetVersion.objects.create",
                side_effect=RuntimeError("private details"),
            ):
                response = self.post(
                    "clean/",
                    {**self.operation, "preview_token": token, "confirmed": True},
                )
        self.assertNotIn("private details", str(logs.output))
        self.assertEqual(response.status_code, 500)
        self.assertNotIn("private details", response.content.decode())
        self.assertEqual(len(list(Path(self.directory.name).rglob("*.csv"))), 1)
        self.assertEqual(DatasetVersion.objects.count(), 1)

    def test_noop_and_version_limit(self):
        operation = {**self.operation, "column": "c", "operation": "fill_mode"}
        token = self.post("preview-clean/", operation).json()["preview_token"]
        self.assertEqual(
            self.post(
                "clean/", {**operation, "preview_token": token, "confirmed": True}
            ).status_code,
            400,
        )
        token = self.post("preview-clean/", self.operation).json()["preview_token"]
        with override_settings(MAX_VERSIONS=0):
            self.assertEqual(
                self.post(
                    "clean/",
                    {**self.operation, "preview_token": token, "confirmed": True},
                ).status_code,
                400,
            )

    def test_actual_stream_limit(self):
        with override_settings(MAX_UPLOAD_BYTES=len(self.original)):
            accepted = self.client.post(
                "/api/datasets/upload/",
                {"file": SimpleUploadedFile("equal.csv", self.original)},
            )
            rejected = self.client.post(
                "/api/datasets/upload/",
                {"file": SimpleUploadedFile("over.csv", self.original + b"\n")},
            )
        self.assertEqual(accepted.status_code, 201)
        self.assertEqual(rejected.status_code, 413)
