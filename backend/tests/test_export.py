import csv
import io

from django.test import SimpleTestCase

from datasets.models import Dataset
from engine.validators import parse_csv
from reports.exporter import dangerous, safe_csv
from reports.services import operation_log
from tests.helpers import WorkflowFixture


class ExportTests(SimpleTestCase):
    def test_full_width_unicode_whitespace_and_separator_quoting(self):
        for value in [
            "＝1+1",
            "\u2003+cmd",
            "\ufeff@link",
            "\tplain",
            "\n=cmd",
            "-1",
            "＠link",
        ]:
            self.assertTrue(dangerous(value))
        self.assertFalse(dangerous("safe"))
        self.assertFalse(dangerous(""))
        data, _ = safe_csv(parse_csv(b'a,b\n"comma,quote""",safe\n', "x.csv"))
        self.assertEqual(
            list(csv.reader(io.StringIO(data.decode())))[1][0], 'comma,quote"'
        )

    def test_formula_defense_in_headers_cells_and_whitespace(self):
        frame = parse_csv(
            b"=header,value\n=SUM(A1),safe\n +cmd,001\n-1,@link\n", "x.csv"
        )
        data, escaped = safe_csv(frame)
        rows = list(csv.reader(io.StringIO(data.decode())))
        self.assertEqual(escaped, 5)
        self.assertEqual(rows[0][0], "'=header")
        self.assertEqual(rows[2][1], "001")
        self.assertEqual(frame.iloc[0, 0], "=SUM(A1)")


class DownloadWorkflowTests(WorkflowFixture):
    def test_history_is_bound_to_its_source_version(self):
        source = Dataset.objects.select_related("latest_version").get(
            id=self.dataset_id
        )
        preview = self.post("preview-clean/", self.operation).json()
        applied = self.post(
            "clean/",
            {
                **self.operation,
                "preview_token": preview["preview_token"],
                "confirmed": True,
            },
        )
        self.assertEqual(applied.status_code, 201)
        history = operation_log(source)
        self.assertEqual(history["source_version"], self.source_version)
        self.assertEqual(history["operations"], [])
        self.assertEqual(len(history["versions"]), 1)

    def test_download_log_report_and_version_scope(self):
        preview = self.post("preview-clean/", self.operation).json()
        applied = self.post(
            "clean/",
            {
                **self.operation,
                "preview_token": preview["preview_token"],
                "confirmed": True,
            },
        )
        self.assertEqual(applied.status_code, 201)
        response = self.client.get(self.url + "download/")
        self.assertEqual(response.status_code, 200)
        rows = list(
            csv.reader(io.StringIO(b"".join(response.streaming_content).decode()))
        )
        self.assertEqual(rows[3][0], "3")
        original = self.client.get(
            self.url + f"download/?version={self.source_version}"
        )
        self.assertIn(b"NA", b"".join(original.streaming_content))
        self.assertEqual(
            self.client.get(self.url + "download/?version=../../private").status_code,
            400,
        )
        self.assertEqual(
            self.client.get(
                self.url + "download/?version=00000000-0000-0000-0000-000000000000"
            ).status_code,
            404,
        )
        log = self.client.get(self.url + "history/").json()
        self.assertEqual(log["operations"][0]["affected_rows"], 1)
        self.assertEqual(log["operations"][0]["source_version"], self.source_version)
        self.assertNotIn("sample_changes", log["operations"][0]["result"])
        self.assertEqual(len(log["versions"]), 2)
        self.assertIn(
            "attachment",
            self.client.get(self.url + "history/?download=1")["Content-Disposition"],
        )
        self.assertIn("summary", self.client.get(self.url + "report/").json())
