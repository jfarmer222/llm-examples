#!/usr/bin/env python3
"""Audit a GBB price ladder from a normalized SKU CSV.

    python scripts/ladder_audit.py --skus examples/sample_linesheet.csv
    python scripts/ladder_audit.py --skus line.csv --format json > audit.json
    python scripts/ladder_audit.py --skus line.csv --severity FLAG

Stdlib only. Reads thresholds from lib/standards.py.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib import audit, standards  # noqa: E402
from lib.skus import load_csv  # noqa: E402


def build_report(skus, findings) -> dict:
    summary = audit.summarize(findings)
    return {
        "summary": summary,
        "tiers": [asdict(audit.tier_stats(skus, tier)) for tier in standards.TIERS],
        "findings": [asdict(f) for f in findings],
    }


def render_text(skus, findings, report) -> str:
    out = []
    counts = report["summary"]["counts"]
    out.append("GBB LADDER AUDIT")
    out.append("=" * 64)
    out.append(f"SKUs analyzed: {len(skus)}")
    categories = sorted({s.category for s in skus})
    out.append(f"Category: {', '.join(categories) if categories else 'n/a'}")
    out.append(
        f"Verdict: {report['summary']['verdict']}  "
        f"({counts[audit.FAIL]} FAIL / {counts[audit.FLAG]} FLAG / {counts[audit.PASS]} PASS)"
    )
    out.append("")

    out.append("TIER SUMMARY")
    out.append("-" * 64)
    header = f"{'Tier':<8}{'SKUs':>5}{'Median':>11}{'Range':>20}{'Margin':>9}{'GM$':>10}"
    out.append(header)
    for row in report["tiers"]:
        median = f"${row['median_retail']:,.0f}" if row["median_retail"] else "-"
        if row["min_retail"] is not None:
            rng = f"${row['min_retail']:,.0f}-${row['max_retail']:,.0f}"
        else:
            rng = "-"
        margin = f"{row['median_margin']:.1%}" if row["median_margin"] is not None else "-"
        gm = f"${row['median_margin_dollars']:,.0f}" if row["median_margin_dollars"] else "-"
        out.append(f"{row['tier']:<8}{row['count']:>5}{median:>11}{rng:>20}{margin:>9}{gm:>10}")
    out.append("")

    for severity in (audit.FAIL, audit.FLAG, audit.PASS):
        group = [f for f in findings if f.severity == severity]
        if not group:
            continue
        out.append(f"{severity} ({len(group)})")
        out.append("-" * 64)
        for f in group:
            out.append(f"  [{f.check}] {f.scope}")
            out.append(f"    {f.message}")
            if f.action:
                out.append(f"    -> {f.action}")
        out.append("")

    return "\n".join(out)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--skus", required=True, help="normalized SKU CSV (see normalize_linesheet.py)")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument(
        "--severity",
        choices=(audit.FAIL, audit.FLAG, audit.PASS),
        help="only report findings at or worse than this severity",
    )
    args = parser.parse_args(argv)

    try:
        skus, errors = load_csv(args.skus)
    except FileNotFoundError:
        print(f"error: no such file: {args.skus}", file=sys.stderr)
        return 2

    for err in errors:
        print(f"warning: skipped {err}", file=sys.stderr)

    if not skus:
        print("error: no usable SKUs loaded", file=sys.stderr)
        return 2

    all_findings = audit.run_audit(skus)
    # The summary always reflects the full audit; --severity filters only what
    # gets printed, so a filtered run can never look cleaner than it is.
    report = build_report(skus, all_findings)

    findings = all_findings
    if args.severity:
        cutoff = audit.SEVERITY_ORDER[args.severity]
        findings = [f for f in all_findings if audit.SEVERITY_ORDER[f.severity] <= cutoff]
    report["findings"] = [asdict(f) for f in findings]

    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        print(render_text(skus, findings, report))

    return 1 if report["summary"]["counts"][audit.FAIL] else 0


if __name__ == "__main__":
    raise SystemExit(main())
