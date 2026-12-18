"""Deterministic local benchmark; generated data is synthetic, never user data."""

import argparse
import io
import csv
import json
import platform
import time
import tracemalloc
from engine.validators import parse_csv
from engine.profiler import profile_dataset
from engine.detectors import detect_issues
from engine.recommender import recommend


def run(rows: int) -> dict:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["record_id", "age", "city", "spend", "group", "date"])
    for i in range(rows):
        writer.writerow(
            [
                f"R{i:07}",
                "" if i % 13 == 0 else 18 + i % 60,
                ["London", "Paris", "Tokyo"][i % 3],
                10 + i % 200,
                "A" if i % 2 else "B",
                f"2026-01-{i % 28 + 1:02}",
            ]
        )
    data = buffer.getvalue().encode()
    tracemalloc.start()
    started = time.perf_counter()
    frame = parse_csv(data, "synthetic-benchmark.csv")
    profile = profile_dataset(frame)
    findings = detect_issues(frame)
    recommendations = recommend(findings, profile)
    elapsed = time.perf_counter() - started
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {
        "fixture": "deterministic synthetic six-column CSV",
        "rows": rows,
        "columns": 6,
        "file_bytes": len(data),
        "elapsed_seconds": round(elapsed, 3),
        "peak_traced_python_mib": round(peak / 1048576, 2),
        "finding_count": len(findings),
        "recommendation_count": len(recommendations),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "scope": "parse + profile + detectors + recommendations; tracemalloc enabled; no HTTP or database; traced peak is not total process RSS",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=10000)
    args = parser.parse_args()
    if not 1 <= args.rows <= 100000:
        parser.error("Use 1–100000 rows.")
    print(json.dumps(run(args.rows), indent=2))
