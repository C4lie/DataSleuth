from django.test import SimpleTestCase

from engine.detectors import detect_issues
from engine.profiler import profile_dataset
from engine.recommender import recommend
from engine.validators import parse_csv


class RecommendationTests(SimpleTestCase):
    def test_rules_have_complete_explanations_and_no_outlier_deletion(self):
        frame = parse_csv(
            b"n,category,mixed\n1,A,1\n2,B,bad\n2,B,bad\n3,A,2\n100,,3\nNA,B,4\n",
            "x.csv",
        )
        findings = detect_issues(frame)
        profile = profile_dataset(frame)
        results = recommend(findings, profile)
        self.assertEqual(results, recommend(findings, profile))
        operations = {r["operation"] for r in results}
        self.assertTrue(
            {
                "fill_numeric_median",
                "fill_mode",
                "fill_category",
                "convert_numeric",
                "remove_exact_duplicates",
            }.issubset(operations)
        )
        outlier = next(f for f in findings if f["issue_type"] == "numeric_outlier")
        self.assertEqual(
            next(r for r in results if r["issue_reference"] == outlier["id"])[
                "operation"
            ],
            "review",
        )
        for result in results:
            for key in [
                "issue_reference",
                "reason",
                "assumptions",
                "risk",
                "expected_impact",
                "explanation",
            ]:
                self.assertTrue(result[key])

    def test_empty_column_does_not_recommend_undefined_median_or_mode(self):
        frame = parse_csv(b"a\nNA\nnull\n", "x.csv")
        results = recommend(detect_issues(frame), profile_dataset(frame))
        self.assertEqual([r["operation"] for r in results], ["fill_category"])
