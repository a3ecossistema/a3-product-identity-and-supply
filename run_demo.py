#!/usr/bin/env python3
"""Run the Open Food Facts demonstration over a list of barcodes.

Usage: python3 run_demo.py [path/to/barcodes.txt]
Writes output/report.json and output/report.md. Read-only against the API.
"""
from __future__ import annotations

import pathlib
import sys
import time

from a3_off import client, model, report

ROOT = pathlib.Path(__file__).resolve().parent


def main() -> int:
    list_path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "barcodes.txt"
    barcodes = [line.strip() for line in list_path.read_text(encoding="utf-8").splitlines()
                if line.strip() and not line.startswith("#")]
    records = []
    for index, barcode in enumerate(barcodes):
        if index:
            time.sleep(1.5)  # the API asks for polite spacing between requests
        print(f"fetching {barcode} ...", flush=True)
        try:
            raw = client.fetch_product(barcode)
            records.append(model.split_product(raw))
        except RuntimeError as error:
            records.append(model.failed_record(barcode, str(error)))
    summary = model.summarise(records)
    json_path, md_path = report.write(records, summary, ROOT / "output")
    print(f"\nfound {summary['products_found']}/{summary['products_requested']} products")
    print("average identity completeness:", summary["average_identity_completeness"])
    print("economic fields verified:", summary["economic_fields_verified"])
    print("wrote", json_path)
    print("wrote", md_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
