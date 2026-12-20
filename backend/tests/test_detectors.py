from django.test import SimpleTestCase

from engine.detectors import detect_issues
from engine.validators import parse_csv


class DetectorTests(SimpleTestCase):
    def detect(self, text):
        return detect_issues(parse_csv(text.encode(), "test.csv"))

    def test_missing_duplicates_constants_and_types(self):
        findings = self.detect("a,b,c\n1,x,yes\n1,x,yes\n2,x,yes\nNA,x,no\nbad,x,yes\n")
        by_type = {f["issue_type"]: f for f in findings}
        self.assertEqual(by_type["missing_values"]["count"], 1)
        self.assertEqual(by_type["missing_values"]["percentage"], 20)
        self.assertEqual(by_type["duplicate_rows"]["count"], 1)
        self.assertEqual(by_type["constant_column"]["column"], "b")
        self.assertEqual(by_type["type_inconsistency"]["count"], 1)
        for finding in findings:
            self.assertTrue(finding["explanation"])
            self.assertIn("evidence", finding)

    def test_iqr_marks_rare_value_without_changing_data(self):
        frame = parse_csv(b"value\n1\n2\n2\n3\n100\n", "test.csv")
        findings = detect_issues(frame)
        outlier = next(f for f in findings if f["issue_type"] == "numeric_outlier")
        self.assertEqual(outlier["count"], 1)
        self.assertEqual(outlier["evidence"]["upper_bound"], 4.5)
        self.assertEqual(frame.iloc[-1, 0], "100")
        self.assertIn("does not mean incorrect", outlier["explanation"])

    def test_identifier_warning_and_empty_column(self):
        findings = self.detect("user_id,empty\n1,\n2,\n3,\n4,\n5,\n")
        identifier = next(f for f in findings if f["issue_type"] == "high_cardinality")
        self.assertTrue(identifier["evidence"]["id_like_name"])
        self.assertNotIn("constant_column", [f["issue_type"] for f in findings])

    def test_small_normal_numeric_has_no_outlier(self):
        self.assertFalse(self.detect("n\n1\n2\n3\n"))
