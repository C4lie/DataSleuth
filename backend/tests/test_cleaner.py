from django.test import SimpleTestCase

from engine.cleaner import clean
from engine.validators import DataError, parse_csv


class CleanerTests(SimpleTestCase):
    def setUp(self):
        self.frame = parse_csv(
            b"n,c,mixed\n1,A,001\n3,B,bad\nNA,,2\n3,B,bad\n", "x.csv"
        )

    def test_each_operation_and_untouched_values(self):
        cases = [
            ("fill_numeric_median", "n", {}, 1),
            ("fill_mode", "c", {}, 1),
            ("fill_category", "c", {"value": "Unknown"}, 1),
            ("remove_exact_duplicates", None, {}, 1),
            ("convert_numeric", "mixed", {"invalid_to_missing": True}, 3),
        ]
        for op, column, params, expected in cases:
            with self.subTest(op=op):
                result = clean(self.frame, op, column, params)
                self.assertEqual(result.impact["affected_rows"], expected)
                self.assertTrue(result.impact["sample_changes"])
                self.assertEqual(self.frame.iloc[0]["mixed"], "001")
        median = clean(self.frame, "fill_numeric_median", "n", {}).frame
        self.assertEqual(median.iloc[2]["n"], "3")
        self.assertEqual(median["mixed"].tolist(), self.frame["mixed"].tolist())

    def test_mode_ties_choose_first_observed(self):
        result = clean(parse_csv(b"c\nB\nA\nNA", "x.csv"), "fill_mode", "c", {})
        self.assertEqual(result.frame.iloc[2, 0], "B")

    def test_numeric_conversion_preserves_large_integer_precision(self):
        result = clean(
            parse_csv(b"n\n9007199254740993\nwrong\n", "x.csv"),
            "convert_numeric",
            "n",
            {"invalid_to_missing": True},
        )
        self.assertEqual(result.frame.iloc[0, 0], "9007199254740993")

    def test_output_row_indices_match_new_csv_positions(self):
        result = clean(
            parse_csv(b"n\n1\n1\n2\n", "x.csv"), "remove_exact_duplicates", None, {}
        )
        self.assertEqual(result.frame.index.tolist(), [0, 1])

    def test_invalid_operations_parameters_and_columns(self):
        cases = [
            ("eval", None, {}),
            ("fill_numeric_median", "mixed", {}),
            ("fill_numeric_median", "missing", {}),
            ("fill_mode", "c", {"extra": 1}),
            ("fill_category", "c", {"value": "NA"}),
            ("fill_category", "c", {"value": "\n"}),
            ("convert_numeric", "mixed", {}),
            ("convert_numeric", "mixed", {"invalid_to_missing": 1}),
            ("remove_exact_duplicates", "c", {}),
        ]
        for op, col, params in cases:
            with self.subTest(op=op, params=params), self.assertRaises(DataError):
                clean(self.frame, op, col, params)
