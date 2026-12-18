# Synthetic test fixtures

All CSVs in this directory and `frontend/public/sample.csv` were authored for DataSleuth testing. They are invented records, not real user or third-party datasets. No third-party dataset licence applies. Valid fixtures cover numeric/categorical columns, missing tokens, duplicates, constant/near-constant columns, rare legitimate values and IQR outliers, mixed numeric/text, ISO and ambiguous dates, UTF-8 BOM/non-ASCII and formula-risk values. Empty/header-only/malformed fixtures are intentionally invalid.

The exact 20 MiB and above-limit files are generated in memory by `test_edge_cases.py` to avoid committing large files. Other size/row/column/cell boundaries are configurable tests. Fixture tests execute parsing, profiling, detection and safe CSV round trips. Expected behavior is asserted separately by focused unit/API tests.
