#!/usr/bin/env python3
"""Margin math for a single SKU or a whole ladder.

Single SKU, working backward from retail:
    python scripts/margin_model.py --category sofa --tier Better --retail 1199

Single SKU, working forward from a vendor's cost:
    python scripts/margin_model.py --category sofa --tier Better --cogs 520

Whole ladder, from a normalized CSV:
    python scripts/margin_model.py --skus examples/sample_linesheet.csv

Stdlib only.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib import standards  # noqa: E402
from lib.skus import load_csv  # noqa: E402


def model_from_retail(category: str, tier: str, retail: float, freight: float = 0.0) -> dict:
    """Given a retail price, what COGS envelope does each margin target imply?"""
    low, high = standards.MARGIN_BANDS[category][tier]
    return {
        "mode": "backward",
        "category": category,
        "tier": tier,
        "retail": retail,
        "margin_band": [low, high],
        "max_landed_cogs_at_floor": standards.allowable_cogs(retail, low),
        "max_landed_cogs_at_ceiling": standards.allowable_cogs(retail, high),
        "freight_allowance": freight,
        "max_fob_at_floor": standards.allowable_cogs(retail, low) - freight,
        "gm_dollars_at_floor": retail * low,
        "gm_dollars_at_ceiling": retail * high,
        "on_gravity_point": abs(standards.nearest_gravity_point(retail) - retail) < 1,
        "nearest_gravity_point": standards.nearest_gravity_point(retail),
    }


def model_from_cogs(category: str, tier: str, cogs: float, freight: float = 0.0) -> dict:
    """Given a landed cost, what retail does each margin target require?"""
    low, high = standards.MARGIN_BANDS[category][tier]
    landed = cogs + freight
    at_floor = standards.required_retail(landed, low)
    at_ceiling = standards.required_retail(landed, high)
    band_low, band_high = standards.PRICE_BANDS[category][tier]
    # Must be at or above the floor price: snapping to the *nearest* gravity
    # point can land under the margin floor this call exists to clear.
    suggested = standards.gravity_point_at_or_above(at_floor)
    return {
        "mode": "forward",
        "category": category,
        "tier": tier,
        "landed_cogs": landed,
        "margin_band": [low, high],
        "required_retail_at_floor": at_floor,
        "required_retail_at_ceiling": at_ceiling,
        "suggested_retail": suggested,
        "margin_at_suggested": standards.margin_rate(suggested, landed),
        "tier_price_band": [band_low, band_high],
        "fits_tier_band": band_low <= suggested <= band_high,
    }


def model_ladder(path: str) -> dict:
    skus, errors = load_csv(path)
    rows = []
    for sku in skus:
        landed = sku.landed_cogs
        row = {
            "sku": sku.sku,
            "tier": sku.tier,
            "category": sku.category,
            "retail": sku.retail,
            "landed_cogs": landed,
            "margin_rate": sku.margin_rate,
            "margin_dollars": sku.margin_dollars,
        }
        if sku.tier and landed is not None:
            low, high = standards.MARGIN_BANDS[sku.category][sku.tier]
            row["margin_band"] = [low, high]
            row["in_band"] = low <= sku.margin_rate <= high
            row["gap_to_floor"] = standards.allowable_cogs(sku.retail, low) - landed
        rows.append(row)

    tiers = {}
    for tier in standards.TIERS:
        members = [r for r in rows if r["tier"] == tier and r["margin_dollars"] is not None]
        if members:
            tiers[tier] = {
                "count": len(members),
                "avg_margin_dollars": sum(r["margin_dollars"] for r in members) / len(members),
                "avg_margin_rate": sum(r["margin_rate"] for r in members) / len(members),
            }

    # The sell-up prize: margin dollars at Best relative to Good.
    if standards.GOOD in tiers and standards.BEST in tiers:
        good_gm = tiers[standards.GOOD]["avg_margin_dollars"]
        best_gm = tiers[standards.BEST]["avg_margin_dollars"]
        multiple = best_gm / good_gm if good_gm else None
    else:
        multiple = None

    return {
        "mode": "ladder",
        "errors": errors,
        "skus": rows,
        "tiers": tiers,
        "best_to_good_margin_dollar_multiple": multiple,
    }


def render(result: dict) -> str:
    out = []
    if result["mode"] == "backward":
        low, high = result["margin_band"]
        out.append(f"{result['tier']} {result['category']} at ${result['retail']:,.0f}")
        out.append("=" * 52)
        out.append(f"Target margin band:      {low:.0%} - {high:.0%}")
        out.append(
            f"Landed COGS envelope:    ${result['max_landed_cogs_at_ceiling']:,.0f} "
            f"- ${result['max_landed_cogs_at_floor']:,.0f}"
        )
        if result["freight_allowance"]:
            out.append(
                f"Max FOB (after ${result['freight_allowance']:,.0f} freight): "
                f"${result['max_fob_at_floor']:,.0f}"
            )
        out.append(
            f"Gross margin dollars:    ${result['gm_dollars_at_floor']:,.0f} "
            f"- ${result['gm_dollars_at_ceiling']:,.0f}"
        )
        if not result["on_gravity_point"]:
            out.append(
                f"NOTE: ${result['retail']:,.0f} is off-grid — "
                f"nearest gravity point is ${result['nearest_gravity_point']:,}."
            )
    elif result["mode"] == "forward":
        low, high = result["margin_band"]
        out.append(f"{result['tier']} {result['category']} at ${result['landed_cogs']:,.0f} landed")
        out.append("=" * 52)
        out.append(f"Target margin band:      {low:.0%} - {high:.0%}")
        out.append(
            f"Required retail:         ${result['required_retail_at_floor']:,.0f} "
            f"(at {low:.0%}) - ${result['required_retail_at_ceiling']:,.0f} "
            f"(at {high:.0%})"
        )
        out.append(
            f"Suggested retail:        ${result['suggested_retail']:,} "
            f"-> {result['margin_at_suggested']:.1%} margin"
        )
        band_low, band_high = result["tier_price_band"]
        verdict = "fits" if result["fits_tier_band"] else "FALLS OUTSIDE"
        out.append(f"{result['tier']} price band:      ${band_low:,} - ${band_high:,} ({verdict})")
        if not result["fits_tier_band"]:
            out.append("")
            out.append("The price this cost requires does not land in the tier's band.")
            out.append("Options: negotiate the cost down, accept a lower margin to hold")
            out.append("the price point, or move the SKU to the adjacent tier.")
    else:
        out.append("LADDER MARGIN MODEL")
        out.append("=" * 72)
        header = f"{'SKU':<22}{'Tier':<8}{'Retail':>9}{'Landed':>9}{'GM%':>8}{'GM$':>9}{'':>4}"
        out.append(header)
        for row in result["skus"]:
            retail = f"${row['retail']:,.0f}"
            landed = f"${row['landed_cogs']:,.0f}" if row["landed_cogs"] is not None else "-"
            rate = f"{row['margin_rate']:.1%}" if row["margin_rate"] is not None else "-"
            gm = f"${row['margin_dollars']:,.0f}" if row["margin_dollars"] is not None else "-"
            mark = "" if row.get("in_band", True) else "  <<"
            out.append(
                f"{row['sku'][:21]:<22}{str(row['tier'] or '-'):<8}"
                f"{retail:>9}{landed:>9}{rate:>8}{gm:>9}{mark:>4}"
            )
        out.append("")
        for tier, stats in result["tiers"].items():
            out.append(
                f"{tier:<8} n={stats['count']:<3} "
                f"avg GM% {stats['avg_margin_rate']:.1%}  "
                f"avg GM$ ${stats['avg_margin_dollars']:,.0f}"
            )
        if result["best_to_good_margin_dollar_multiple"]:
            m = result["best_to_good_margin_dollar_multiple"]
            out.append("")
            out.append(f"One Best sale earns the margin of {m:.1f} Good sales.")
        for err in result["errors"]:
            out.append(f"warning: skipped {err}")
    return "\n".join(out)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--skus", help="normalized SKU CSV; models the whole ladder")
    parser.add_argument("--category", help="sofa | sectional | recliner | mattress")
    parser.add_argument("--tier", help="Good | Better | Best")
    parser.add_argument("--retail", type=float, help="retail price (works backward to COGS)")
    parser.add_argument("--cogs", type=float, help="landed cost (works forward to retail)")
    parser.add_argument("--freight", type=float, default=0.0, help="freight per unit, added to COGS")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)

    try:
        if args.skus:
            result = model_ladder(args.skus)
        else:
            if not (args.category and args.tier):
                parser.error("--category and --tier are required without --skus")
            if (args.retail is None) == (args.cogs is None):
                parser.error("pass exactly one of --retail or --cogs")
            category = standards.normalize_category(args.category)
            tier = standards.normalize_tier(args.tier)
            if args.retail is not None:
                result = model_from_retail(category, tier, args.retail, args.freight)
            else:
                result = model_from_cogs(category, tier, args.cogs, args.freight)
    except (ValueError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    print(json.dumps(result, indent=2) if args.format == "json" else render(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
