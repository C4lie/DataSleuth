import json
import tempfile
from pathlib import Path

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings


class PrivateStorageTestCase(TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.override = override_settings(PRIVATE_STORAGE=Path(self.directory.name))
        self.override.enable()
        self.addCleanup(self.override.disable)


class WorkflowFixture(PrivateStorageTestCase):
    def setUp(self):
        super().setUp()
        self.original = b"n,c\n1,A\n3,B\nNA,B\n3,B\n"
        uploaded = self.client.post(
            "/api/datasets/upload/",
            {"file": SimpleUploadedFile("x.csv", self.original)},
        ).json()
        self.dataset_id = uploaded["id"]
        self.url = f"/api/datasets/{self.dataset_id}/"
        self.source_version = uploaded["source_version"]
        self.operation = {
            "operation": "fill_numeric_median",
            "column": "n",
            "parameters": {},
            "source_version": self.source_version,
        }

    def post(self, endpoint, data):
        return self.client.post(
            self.url + endpoint, json.dumps(data), content_type="application/json"
        )
