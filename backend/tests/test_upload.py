from pathlib import Path

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, override_settings

from datasets.models import Dataset
from engine.validators import DataError, parse_csv
from tests.helpers import PrivateStorageTestCase


class ParserTests(SimpleTestCase):
    def test_text_header_starting_with_mz_is_not_an_executable(self):
        self.assertEqual(len(parse_csv(b"MZ_code,value\nA,1\n", "x.csv")), 1)

    def test_utf8_bom_and_values_preserved(self):
        frame = parse_csv("\ufeffname,code\nJosé,001\n".encode(), "data.csv")
        self.assertEqual(frame.iloc[0].tolist(), ["José", "001"])

    def test_invalid_inputs(self):
        cases = [
            b"",
            b"a,b\n",
            b"1,2\n3,4\n",
            b"a,a\n1,2\n",
            b"a,\n1,2\n",
            b"a,b\n1\n",
            b'a,b\n"unclosed,2',
            b"a;b\n1;2",
            b"\xff",
            b"a\n\x00",
        ]
        for data in cases:
            with self.subTest(data=data), self.assertRaises(DataError):
                parse_csv(data, "data.csv")

    def test_bounds_and_names(self):
        data = b"a,b\n1,2\n"
        self.assertEqual(len(parse_csv(data, "x.csv", max_bytes=len(data))), 1)
        for params in [
            {"max_bytes": len(data) - 1},
            {"max_rows": 0},
            {"max_columns": 1},
        ]:
            with self.assertRaises(DataError):
                parse_csv(data, "x.csv", **params)
        for name in ["../x.csv", "C:\\x.csv", "x.exe"]:
            with self.assertRaises(DataError):
                parse_csv(data, name)


class UploadTests(PrivateStorageTestCase):
    def test_upload_preserves_source_privately(self):
        data = b"a,b\n1,2\n"
        response = self.client.post(
            "/api/datasets/upload/", {"file": SimpleUploadedFile("test.csv", data)}
        )
        self.assertEqual(response.status_code, 201, response.content)
        dataset = Dataset.objects.get()
        path = Path(self.directory.name) / dataset.latest_version.storage_name
        self.assertEqual(path.read_bytes(), data)
        self.assertNotIn("test.csv", str(path))
        self.assertNotIn("storage_name", response.json())
        self.assertIn(
            "generated_at",
            self.client.get(f"/api/datasets/{dataset.id}/profile/").json(),
        )
        self.assertEqual(
            self.client.get(f"/api/datasets/{dataset.id}/profile/").json()["row_count"],
            1,
        )

    def test_errors_leave_no_records(self):
        for name, data in [("x.exe", b"a\n1"), ("x.csv", b""), ("x.csv", b"a,b\n1")]:
            response = self.client.post(
                "/api/datasets/upload/", {"file": SimpleUploadedFile(name, data)}
            )
            self.assertEqual(response.status_code, 400)
        self.assertFalse(Dataset.objects.exists())
        self.assertEqual(self.client.post("/api/datasets/upload/").status_code, 400)
        with override_settings(MAX_UPLOAD_BYTES=5):
            self.assertEqual(
                self.client.post(
                    "/api/datasets/upload/",
                    {"file": SimpleUploadedFile("x.csv", b"a,b\n1,2")},
                ).status_code,
                413,
            )
