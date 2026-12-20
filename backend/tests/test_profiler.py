import json
import warnings

from django.test import SimpleTestCase

from engine.profiler import profile_dataset
from engine.validators import parse_csv


class ProfilerTests(SimpleTestCase):
    def test_unrepresentable_standard_deviation_is_null_without_runtime_warning(self):
        with warnings.catch_warnings():
            warnings.simplefilter("error", RuntimeWarning)
            profile = self.profile("n\n1.7e308\n-1.7e308\n")
        self.assertIsNone(profile["columns"][0]["statistics"]["std"])
        json.dumps(profile, allow_nan=False)

    def profile(self, text):
        return profile_dataset(parse_csv(text.encode(), "fixture.csv"))

    def test_numeric_categorical_missing_and_duplicates(self):
        profile = self.profile("amount,group\n1,A\n2,B\n2,B\nN/A,\n")
        amount, group = profile["columns"]
        self.assertEqual(profile["row_count"], 4)
        self.assertEqual(profile["duplicate_row_count"], 1)
        self.assertEqual(amount["missing_count"], 1)
        self.assertEqual(amount["statistics"]["median"], 2)
        self.assertAlmostEqual(amount["statistics"]["mean"], 5 / 3)
        self.assertEqual(sum(b["count"] for b in amount["distribution"]), 3)
        self.assertEqual(group["unique_count"], 2)
        self.assertEqual(group["top_values"][0], {"value": "B", "count": 2})

    def test_mixed_dates_and_nonfinite_json(self):
        profile = self.profile(
            "mixed,date,ambiguous,empty,extreme\n1,2026-01-01,01/02/2026,,1e308\nx,2026-01-02,02/01/2026,NA,-1e308\n"
        )
        columns = profile["columns"]
        self.assertEqual(
            [c["type"] for c in columns],
            ["mixed", "date-like", "text", "empty", "numeric"],
        )
        json.dumps(profile, allow_nan=False)
        huge_constant = self.profile("a\n1.7e308\n1.7e308\n")
        self.assertEqual(
            huge_constant["columns"][0]["distribution"][0]["upper"], 1.7e308
        )
        profile = self.profile("a\ninf\nNaN\n")
        json.dumps(profile, allow_nan=False)

    def test_bounded_preview_and_empty_frame(self):
        import pandas as pd

        profile = self.profile("a\n" + "\n".join(str(n) for n in range(30)))
        self.assertEqual(len(profile["preview"]), 10)
        self.assertEqual(profile_dataset(pd.DataFrame({"a": []}))["row_count"], 0)
