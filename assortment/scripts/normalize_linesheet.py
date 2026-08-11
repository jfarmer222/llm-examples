#!/usr/bin/env python3
"""Normalize a vendor line sheet (CSV/TSV) into the canonical SKU schema.

    python scripts/normalize_linesheet.py --input vendor.csv --output line.csv
    python scripts/normalize_linesheet.py --input vendor.csv --inspect

XLSX and PDF line sheets: convert to CSV first with the `xlsx` or `pdf` skill,
then run this. Those skills carry the parsing tooling; this pack stays stdlib.

`--inspect` shows the header mapping without writing anything, so you can see
what got dropped before trusting the output.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib.skus import dump_csv, from_row, map_header  # noqa: E402


def sniff_dialect(path: str):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        sample = fh.read(8192)
    try:
        return csv.Sniffer().sniff(sample, delimiters=",\t;|")
    except csv.Error:
        return csv.excel


def read_rows(path: str) -> tuple[list[str], list[dict]]:
    dialect = sniff_dialect(path)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh, dialect=dialect)
        headers = reader.fieldnames or []
        return headers, list(reader)


def build_mapping(headers: list[str]) -> tuple[dict, list[str]]:
    """Return (raw_header -> canonical) and the list of unmapped headers."""
    mapping, unmapped = {}, []
    for header in headers:
        if header is None:
            continue
        canonical = map_header(header)
        if canonical:
            mapping[header] = canonical
        else:
            unmapped.append(header)
    return mapping, unmapped


def normalize(path: str, default_category: str | None, default_tier: str | None):
    headers, raw_rows = read_rows(path)
    mapping, unmapped = build_mapping(headers)

    records, errors = [], []
    for lineno, raw in enumerate(raw_rows, start=2):
        mapped = {}
        for header, value in raw.items():
            canonical = mapping.get(header)
            if canonical and not mapped.get(canonical):
                mapped[canonical] = value
        if default_category and not mapped.get("category"):
            mapped["category"] = default_category
        if default_tier and not mapped.get("tier"):
            mapped["tier"] = default_tier
        try:
            records.append(from_row(mapped))
        except (ValueError, TypeError) as exc:
            label = mapped.get("sku") or f"row {lineno}"
            errors.append(f"{label}: {exc}")
    return records, errors, mapping, unmapped, headers


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--input", required=True, help="vendor CSV/TSV")
    parser.add_argument("--output", help="canonical CSV to write; omit for stdout")
    parser.add_argument("--category", help="fill in category when the sheet omits it")
    parser.add_argument("--tier", help="fill in tier when the sheet omits it")
    parser.add_argument(
        "--inspect", action="store_true", help="show the header mapping and row counts, write nothing"
    )
    args = parser.parse_args(argv)

    try:
        records, errors, mapping, unmapped, headers = normalize(args.input, args.category, args.tier)
    except FileNotFoundError:
        print(f"error: no such file: {args.input}", file=sys.stderr)
        return 2

    if args.inspect:
        print(f"INPUT: {args.input}")
        print(f"Columns found: {len(headers)}")
        print("")
        print("MAPPED")
        print("-" * 56)
        for raw, canonical in sorted(mapping.items(), key=lambda kv: kv[1]):
            print(f"  {raw:<32} -> {canonical}")
        if unmapped:
            print("")
            print("UNMAPPED (ignored)")
            print("-" * 56)
            for header in unmapped:
                print(f"  {header}")
            print("")
            print("Add an alias in lib/skus.py HEADER_ALIASES if any of these matter.")
        missing = [c for c in ("sku", "category", "retail") if c not in mapping.values()]
        if missing:
            print("")
            print(f"REQUIRED COLUMNS NOT FOUND: {', '.join(missing)}")
            if "category" in missing and not args.category:
                print("  Pass --category to fill it in.")
        print("")
        print(f"Rows parsed: {len(records)}   rejected: {len(errors)}")
        for err in errors:
            print(f"  rejected: {err}")
        return 0

    for err in errors:
        print(f"warning: skipped {err}", file=sys.stderr)

    if not records:
        print("error: no usable rows; run with --inspect to see why", file=sys.stderr)
        return 2

    # A missing cost column is not fatal, but it silently voids every margin
    # check downstream — say so loudly rather than emitting blank costs.
    if "cogs" not in mapping.values():
        print(
            "warning: no cost column matched. Margin checks will be skipped. "
            "Unmapped headers: "
            + (", ".join(unmapped) or "none")
            + ". Add an alias in lib/skus.py HEADER_ALIASES if one of those is cost.",
            file=sys.stderr,
        )

    output = dump_csv(records)
    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
        print(f"Wrote {len(records)} SKUs to {args.output}", file=sys.stderr)
        if errors:
            print(f"Rejected {len(errors)} rows — see warnings above.", file=sys.stderr)
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
