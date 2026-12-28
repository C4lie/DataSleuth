import json
from datetime import timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, override_settings
from django.utils import timezone

from datasets.models import Dataset, DatasetVersion
from datasets.storage import read_bytes
from tests.helpers import PrivateStorageTestCase


@override_settings(PUBLIC_MODE=True)
class PublicAccessTests(PrivateStorageTestCase):
    def visitor(self):
        client = Client(enforce_csrf_checks=True)
        response = client.get("/api/session/")
        self.assertEqual(response.status_code, 200)
        return client, response.json()["csrf_token"]

    def upload(self, client, csrf):
        return client.post(
            "/api/datasets/upload/",
            {
                "file": SimpleUploadedFile("x.csv", b"n,c\n1,A\nNA,B\n3,B\n"),
                "consent": "1",
            },
            HTTP_X_CSRFTOKEN=csrf,
        )

    def test_private_workflow_and_all_foreign_endpoints(self):
        owner, csrf = self.visitor()
        stranger, stranger_csrf = self.visitor()
        uploaded = self.upload(owner, csrf)
        self.assertEqual(uploaded.status_code, 201, uploaded.content)
        data = uploaded.json()
        base = f"/api/datasets/{data['id']}/"
        source = DatasetVersion.objects.get(id=data["source_version"])
        original = read_bytes(source)
        operation = {
            "operation": "fill_numeric_median",
            "column": "n",
            "parameters": {},
            "source_version": data["source_version"],
        }
        self.assertEqual(stranger.get("/api/datasets/").json()["datasets"], [])
        for endpoint in [
            "profile/",
            "issues/",
            "recommendations/",
            "download/",
            "history/",
            "history/?download=1",
            "report/",
        ]:
            self.assertEqual(stranger.get(base + endpoint).status_code, 404, endpoint)
            self.assertEqual(owner.get(base + endpoint).status_code, 200, endpoint)
        for endpoint in ["preview-clean/", "clean/"]:
            response = stranger.post(
                base + endpoint,
                json.dumps(operation),
                content_type="application/json",
                HTTP_X_CSRFTOKEN=stranger_csrf,
            )
            self.assertEqual(response.status_code, 404)
        preview = owner.post(
            base + "preview-clean/",
            json.dumps(operation),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=csrf,
        )
        self.assertEqual(preview.status_code, 200, preview.content)
        confirmed = {
            **operation,
            "preview_token": preview.json()["preview_token"],
            "confirmed": True,
        }
        applied = owner.post(
            base + "clean/",
            json.dumps(confirmed),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=csrf,
        )
        self.assertEqual(applied.status_code, 201, applied.content)
        self.assertEqual(read_bytes(source), original)
        self.assertEqual(len(owner.get(base + "history/").json()["operations"]), 1)
        self.assertEqual(stranger.get(base + "download/").status_code, 404)

    def test_csrf_session_tampering_and_cross_origin(self):
        self.assertEqual(
            self.client.get(
                "/api/session/", HTTP_SEC_FETCH_SITE="cross-site"
            ).status_code,
            403,
        )
        self.assertEqual(self.client.get("/api/datasets/").status_code, 403)
        client, csrf = self.visitor()
        self.assertEqual(self.upload(client, "").status_code, 403)
        self.assertEqual(
            client.post(
                "/api/datasets/upload/",
                HTTP_X_CSRFTOKEN=csrf,
                HTTP_ORIGIN="https://evil.example",
            ).status_code,
            403,
        )
        client.cookies["datasleuth_session"] = "forged"
        self.assertEqual(client.get("/api/datasets/").status_code, 403)

    def test_expired_and_unowned_datasets_are_inaccessible(self):
        client, csrf = self.visitor()
        data = self.upload(client, csrf).json()
        dataset = Dataset.objects.get(id=data["id"])
        Dataset.objects.filter(id=dataset.id).update(
            created_at=timezone.now() - timedelta(days=2)
        )
        self.assertEqual(
            client.get(f"/api/datasets/{dataset.id}/profile/").status_code, 404
        )
        Dataset.objects.filter(id=dataset.id).update(
            created_at=timezone.now(), owner=None
        )
        self.assertEqual(client.get("/api/datasets/").json()["datasets"], [])
