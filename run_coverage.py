#!/usr/bin/env python3
"""Measure identity coverage for one or more Open Food Facts category tags.

Usage: python3 run_coverage.py en:condensed-milks [more tags...]
Writes output/coverage.json and output/coverage.md. Read-only against the API.
"""
from __future__ import annotations

import pathlib
import sys
import time

from a3_off import coverage

ROOT = pathlib.Path(__file__).resolve().parent
DEFAULT_TAGS = ["en:condensed-milks", "en:soy-milks", "en:fruit-juices"]


def main() -> int:
    tags = sys.argv[1:] or DEFAULT_TAGS
    results = []
    for index, tag in enumerate(tags):
        if index:
            time.sleep(1.5)
        print(f"fetching {tag} ...", flush=True)
        try:
            results.append(coverage.measure(coverage.fetch_category(tag), tag))
        except RuntimeError as error:
            print(f"  skipped {tag}: {error}")
    json_path, md_path = coverage.write_report(results, ROOT / "output")
    for result in results:
        print(f"{result['category_tag']}: {result['products_sampled']} produtos, "
              f"completude média {result['open_food_facts_completeness_mean']}, "
              f"mais fracos {[w['field'] for w in result['weakest_fields']]}")
    print("wrote", json_path)
    print("wrote", md_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
