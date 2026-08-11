"""GBB ladder audit checks.

Deterministic checks only. Everything here is arithmetic against
`standards.py` — no judgment, no inference. The judgment calls (can this design
be built at this cost, what is the RSA sell story, which gap to fill first)
belong to the skill layer, which reads these findings and reasons over them.

Each check returns Findings. Every FLAG or FAIL carries a specific corrective
action, never just a label.
"""

from __future__ import annotations

import statistics
from dataclasses import dataclass

from . import standards
from .skus import Sku

PASS = "PASS"
FLAG = "FLAG"
FAIL = "FAIL"

#: Sort order for reporting — worst first.
SEVERITY_ORDER = {FAIL: 0, FLAG: 1, PASS: 2}


@dataclass
class Finding:
    check: str
    severity: str
    scope: str
    message: str
    action: str = ""

    def __post_init__(self):
        if self.severity in (FLAG, FAIL) and not self.action:
            raise ValueError(f"{self.check}: a {self.severity} must carry a corrective action")


@dataclass
class TierStats:
    tier: str
    count: int
    median_retail: float | None
    min_retail: float | None
    max_retail: float | None
    median_margin: float | None
    median_landed_cogs: float | None
    median_margin_dollars: float | None


def _median_or_none(values):
    values = [v for v in values if v is not None]
    return statistics.median(values) if values else None


def tier_stats(skus: list[Sku], tier: str) -> TierStats:
    members = [s for s in skus if s.tier == tier]
    retails = [s.retail for s in members]
    return TierStats(
        tier=tier,
        count=len(members),
        median_retail=_median_or_none(retails),
        min_retail=min(retails) if retails else None,
        max_retail=max(retails) if retails else None,
        median_margin=_median_or_none([s.margin_rate for s in members]),
        median_landed_cogs=_median_or_none([s.landed_cogs for s in members]),
        median_margin_dollars=_median_or_none([s.margin_dollars for s in members]),
    )


# --- Individual checks ------------------------------------------------------


def check_tier_price_fit(skus: list[Sku]) -> list[Finding]:
    """Is each SKU priced inside the retail band for the tier it claims?"""
    findings = []
    for sku in skus:
        if not sku.tier:
            findings.append(
                Finding(
                    check="tier_price_fit",
                    severity=FLAG,
                    scope=sku.sku,
                    message=f"No tier assigned (retail ${sku.retail:,.0f}).",
                    action=(
                        f"Assign a tier. At ${sku.retail:,.0f} in {sku.category}, the "
                        f"price bands suggest {_band_for_price(sku.category, sku.retail)}."
                    ),
                )
            )
            continue
        low, high = standards.PRICE_BANDS[sku.category][sku.tier]
        if low <= sku.retail <= high:
            findings.append(
                Finding(
                    check="tier_price_fit",
                    severity=PASS,
                    scope=sku.sku,
                    message=f"${sku.retail:,.0f} sits in the {sku.tier} band (${low:,}-${high:,}).",
                )
            )
        else:
            suggested = _band_for_price(sku.category, sku.retail)
            direction = "below" if sku.retail < low else "above"
            findings.append(
                Finding(
                    check="tier_price_fit",
                    severity=FAIL,
                    scope=sku.sku,
                    message=(
                        f"Tagged {sku.tier} but ${sku.retail:,.0f} is {direction} the "
                        f"{sku.tier} band (${low:,}-${high:,})."
                    ),
                    action=(
                        f"Either retier to {suggested} or reprice into "
                        f"${low:,}-${high:,}. A SKU priced outside its tier band "
                        f"reads as a mistake on the floor."
                    ),
                )
            )
    return findings


def _band_for_price(category: str, price: float) -> str:
    """Which tier band does this price actually fall in?"""
    hits = [
        tier for tier, (low, high) in standards.PRICE_BANDS[category].items() if low <= price <= high
    ]
    if not hits:
        return "no tier band (outside the category's architecture entirely)"
    return " or ".join(hits)


def check_tier_coverage(skus: list[Sku]) -> list[Finding]:
    """Every tier needs product. An empty tier is a hole in the ladder."""
    findings = []
    for tier in standards.TIERS:
        stats = tier_stats(skus, tier)
        if stats.count == 0:
            findings.append(
                Finding(
                    check="tier_coverage",
                    severity=FAIL,
                    scope=tier,
                    message=f"{tier} tier is empty.",
                    action=(
                        f"Source at least one {tier} SKU. With no {tier} product the "
                        f"consumer has nowhere to step, and the ladder cannot do its job."
                    ),
                )
            )
        elif stats.count == 1:
            findings.append(
                Finding(
                    check="tier_coverage",
                    severity=FLAG,
                    scope=tier,
                    message=f"{tier} tier has a single SKU.",
                    action=(
                        f"Add depth at {tier}. One SKU gives the consumer no choice "
                        f"within the tier and leaves the tier exposed if it sells out "
                        f"or gets discontinued."
                    ),
                )
            )
        else:
            findings.append(
                Finding(
                    check="tier_coverage",
                    severity=PASS,
                    scope=tier,
                    message=f"{tier} tier carries {stats.count} SKUs.",
                )
            )
    return findings


def check_step_ups(skus: list[Sku]) -> list[Finding]:
    """Retail gaps between tiers, against the step-up bands."""
    findings = []
    stats = {tier: tier_stats(skus, tier) for tier in standards.TIERS}

    for lower, upper in ((standards.GOOD, standards.BETTER), (standards.BETTER, standards.BEST)):
        lo, hi = stats[lower].median_retail, stats[upper].median_retail
        if lo is None or hi is None:
            continue
        gap = (hi - lo) / lo
        band_low, band_high = standards.STEP_UP_BANDS[(lower, upper)]
        label = f"{lower} -> {upper}"
        detail = (
            f"median ${lo:,.0f} -> ${hi:,.0f} = {gap:.0%} step-up "
            f"(target {band_low:.0%}-{band_high:.0%})"
        )
        if gap < band_low:
            target = lo * (1 + band_low)
            general = (
                ""
                if band_low >= standards.MIN_TIER_GAP
                else f" (the general cross-tier floor is {standards.MIN_TIER_GAP:.0%})"
            )
            findings.append(
                Finding(
                    check="step_up",
                    severity=FAIL,
                    scope=label,
                    message=f"Compressed step-up: {detail}.",
                    action=(
                        f"Widen the gap to at least {band_low:.0%}{general} — move "
                        f"{upper} to ${standards.gravity_point_at_or_above(target):,} or "
                        f"pull {lower} down. Below this there is not enough retail to "
                        f"fund the product improvement and hold margin at the same time."
                    ),
                )
            )
        elif gap > band_high:
            findings.append(
                Finding(
                    check="step_up",
                    severity=FLAG,
                    scope=label,
                    message=f"Wide step-up: {detail}.",
                    action=(
                        f"Either bring {upper} down toward {lo * (1 + band_high):,.0f} "
                        f"or add a SKU between the tiers. A gap this wide loses the "
                        f"{lower} consumer rather than stepping them up."
                    ),
                )
            )
        else:
            findings.append(
                Finding(
                    check="step_up",
                    severity=PASS,
                    scope=label,
                    message=f"Healthy step-up: {detail}.",
                )
            )

    good, best = stats[standards.GOOD].median_retail, stats[standards.BEST].median_retail
    if good and best:
        spread = (best - good) / good
        low, high = standards.TOTAL_SPREAD_BAND
        detail = (
            f"${good:,.0f} -> ${best:,.0f} = {spread:.0%} total spread (target {low:.0%}-{high:.0%})"
        )
        if spread < low:
            findings.append(
                Finding(
                    check="total_spread",
                    severity=FLAG,
                    scope="Good -> Best",
                    message=f"Narrow ladder: {detail}.",
                    action=(
                        "Stretch the ladder — the tiers will feel undifferentiated to "
                        "the consumer at this spread."
                    ),
                )
            )
        elif spread > high:
            findings.append(
                Finding(
                    check="total_spread",
                    severity=FLAG,
                    scope="Good -> Best",
                    message=f"Overstretched ladder: {detail}.",
                    action=(
                        "Best has lost its connection to the Good/Better consumer. "
                        "Either bring Best down or add a bridge SKU."
                    ),
                )
            )
        else:
            findings.append(
                Finding(
                    check="total_spread",
                    severity=PASS,
                    scope="Good -> Best",
                    message=f"Ladder spread is healthy: {detail}.",
                )
            )
    return findings


def check_margin_bands(skus: list[Sku]) -> list[Finding]:
    """Realized margin per SKU against the target band for its tier."""
    findings = []
    for sku in skus:
        if not sku.tier:
            continue
        rate = sku.margin_rate
        if rate is None:
            findings.append(
                Finding(
                    check="margin_band",
                    severity=FLAG,
                    scope=sku.sku,
                    message="No cost on file — margin cannot be computed.",
                    action="Get landed cost from the vendor before this SKU is committed.",
                )
            )
            continue
        low, high = standards.MARGIN_BANDS[sku.category][sku.tier]
        if rate < low:
            shortfall = standards.required_retail(sku.landed_cogs, low)
            reprice_to = standards.gravity_point_at_or_above(shortfall)
            findings.append(
                Finding(
                    check="margin_band",
                    severity=FAIL,
                    scope=sku.sku,
                    message=(f"{rate:.1%} margin is below the {sku.tier} floor of {low:.0%}."),
                    action=(
                        f"Negotiate landed cost down to "
                        f"${standards.allowable_cogs(sku.retail, low):,.0f} "
                        f"(from ${sku.landed_cogs:,.0f}), or reprice to ${reprice_to:,} "
                        f"— it takes ${shortfall:,.0f} to clear {low:.0%}."
                    ),
                )
            )
        elif rate > high:
            findings.append(
                Finding(
                    check="margin_band",
                    severity=FLAG,
                    scope=sku.sku,
                    message=f"{rate:.1%} margin is above the {sku.tier} band ({low:.0%}-{high:.0%}).",
                    action=(
                        "Confirm the price is competitive. Margin above band often means "
                        "the SKU is priced past what the floor will bear, not that the "
                        "buy was unusually good."
                    ),
                )
            )
        else:
            findings.append(
                Finding(
                    check="margin_band",
                    severity=PASS,
                    scope=sku.sku,
                    message=f"{rate:.1%} margin sits in the {sku.tier} band ({low:.0%}-{high:.0%}).",
                )
            )
    return findings


def check_margin_monotonic(skus: list[Sku]) -> list[Finding]:
    """Margin rate must never fall as you climb the ladder."""
    findings = []
    stats = {tier: tier_stats(skus, tier) for tier in standards.TIERS}
    pairs = ((standards.GOOD, standards.BETTER), (standards.BETTER, standards.BEST))
    for lower, upper in pairs:
        lo, hi = stats[lower].median_margin, stats[upper].median_margin
        if lo is None or hi is None:
            continue
        label = f"{lower} -> {upper}"
        if hi < lo:
            findings.append(
                Finding(
                    check="margin_monotonic",
                    severity=FAIL,
                    scope=label,
                    message=(
                        f"Margin rate falls climbing the ladder: {lo:.1%} at {lower} "
                        f"vs {hi:.1%} at {upper}."
                    ),
                    action=(
                        f"Either the {upper} retail is too low or its COGS is too high. "
                        f"Re-examine the product engineering — selling up should never "
                        f"cost margin rate."
                    ),
                )
            )
        else:
            findings.append(
                Finding(
                    check="margin_monotonic",
                    severity=PASS,
                    scope=label,
                    message=f"Margin rate holds or climbs: {lo:.1%} -> {hi:.1%}.",
                )
            )
    return findings


def check_cannibalization(skus: list[Sku]) -> list[Finding]:
    """Cross-tier SKUs priced on top of each other compete instead of laddering."""
    findings = []
    tiered = [s for s in skus if s.tier]
    for i, a in enumerate(tiered):
        for b in tiered[i + 1 :]:
            if a.tier == b.tier or a.category != b.category:
                continue
            lower_price = min(a.retail, b.retail)
            if lower_price <= 0:
                continue
            delta = abs(a.retail - b.retail) / lower_price
            if delta <= standards.CANNIBALIZATION_THRESHOLD:
                findings.append(
                    Finding(
                        check="cannibalization",
                        severity=FLAG,
                        scope=f"{a.sku} vs {b.sku}",
                        message=(
                            f"{a.tier} ${a.retail:,.0f} and {b.tier} ${b.retail:,.0f} are "
                            f"{delta:.0%} apart — different tiers, same price."
                        ),
                        action=(
                            "Separate them or drop one. At this spacing the consumer "
                            "cannot tell which is the step-up, and the two SKUs split "
                            "the same demand."
                        ),
                    )
                )
    if not findings:
        findings.append(
            Finding(
                check="cannibalization",
                severity=PASS,
                scope="ladder",
                message="No cross-tier price collisions.",
            )
        )
    return findings


def check_cover_depth(skus: list[Sku]) -> list[Finding]:
    """Cover counts per tier: thin at Good, open at Best, never sprawling."""
    findings = []
    for sku in skus:
        if not sku.tier or sku.cover_count is None:
            continue
        low, high = standards.COVER_COUNTS[sku.tier]
        n = sku.cover_count
        if n < low:
            findings.append(
                Finding(
                    check="cover_depth",
                    severity=FLAG,
                    scope=sku.sku,
                    message=f"{n} covers at {sku.tier} (expected at least {low}).",
                    action=(
                        f"Open the cover offering to {low}-{high or 'open'}. Too few "
                        f"covers reads as a closeout, not an assortment."
                    ),
                )
            )
        elif high is not None and n > high:
            findings.append(
                Finding(
                    check="cover_depth",
                    severity=FLAG,
                    scope=sku.sku,
                    message=f"{n} covers at {sku.tier} (expected no more than {high}).",
                    action=(
                        f"Cut to {high} or move the overflow to a custom-order program. "
                        f"Cover sprawl at {sku.tier} buys inventory complexity and "
                        f"markdown risk, not incremental sales."
                    ),
                )
            )
        else:
            findings.append(
                Finding(
                    check="cover_depth",
                    severity=PASS,
                    scope=sku.sku,
                    message=f"{n} covers is right for {sku.tier}.",
                )
            )
    return findings


def check_gravity_points(skus: list[Sku]) -> list[Finding]:
    """Prices should land on the numbers consumers anchor to."""
    findings = []
    for sku in skus:
        nearest = standards.nearest_gravity_point(sku.retail)
        if abs(nearest - sku.retail) < 1:
            findings.append(
                Finding(
                    check="gravity_point",
                    severity=PASS,
                    scope=sku.sku,
                    message=f"${sku.retail:,.0f} is a gravity point.",
                )
            )
        else:
            gain = nearest - sku.retail
            findings.append(
                Finding(
                    check="gravity_point",
                    severity=FLAG,
                    scope=sku.sku,
                    message=f"${sku.retail:,.0f} is off-grid; nearest gravity point is ${nearest:,}.",
                    action=(
                        f"Move to ${nearest:,}"
                        + (
                            f" — picks up ${gain:,.0f} of retail at no perceived cost, "
                            f"since the consumer's mental category does not change."
                            if gain > 0
                            else f" — the extra ${-gain:,.0f} is not buying a lower mental "
                            f"category, so it is margin given away."
                        )
                    ),
                )
            )
    return findings


def check_cogs_deltas(skus: list[Sku]) -> list[Finding]:
    """Landed COGS deltas between tiers, and the value multiplier they earn."""
    findings = []
    stats = {tier: tier_stats(skus, tier) for tier in standards.TIERS}
    categories = {s.category for s in skus}
    if len(categories) != 1:
        # Deltas are only meaningful within one category.
        return findings
    category = categories.pop()
    bands = standards.COGS_DELTA_BANDS[category]

    for (lower, upper), (band_low, band_high) in zip(
        ((standards.GOOD, standards.BETTER), (standards.BETTER, standards.BEST)), bands
    ):
        lo_c, hi_c = stats[lower].median_landed_cogs, stats[upper].median_landed_cogs
        lo_r, hi_r = stats[lower].median_retail, stats[upper].median_retail
        if lo_c is None or hi_c is None:
            continue
        label = f"{lower} -> {upper}"
        cogs_delta = hi_c - lo_c
        detail = f"${cogs_delta:,.0f} COGS delta (healthy ${band_low}-${band_high})"

        if cogs_delta <= 0:
            findings.append(
                Finding(
                    check="cogs_delta",
                    severity=FAIL,
                    scope=label,
                    message=f"{upper} costs no more than {lower} (${cogs_delta:,.0f} delta).",
                    action=(
                        f"There is no product improvement funding the step-up. Either "
                        f"{upper} is under-built or {lower} is over-built — the consumer "
                        f"is being asked to pay more for the same thing."
                    ),
                )
            )
        elif cogs_delta < band_low:
            findings.append(
                Finding(
                    check="cogs_delta",
                    severity=FLAG,
                    scope=label,
                    message=f"Thin build-up: {detail}.",
                    action=(
                        f"Invest another ${band_low - cogs_delta:,.0f} into a "
                        f"consumer-perceptible upgrade — lead with "
                        f"{standards.STACKING_PRIORITY[0].lower()}, which is what the "
                        f"consumer feels first."
                    ),
                )
            )
        elif cogs_delta > band_high:
            findings.append(
                Finding(
                    check="cogs_delta",
                    severity=FLAG,
                    scope=label,
                    message=f"Heavy build-up: {detail}.",
                    action=(
                        f"Check for feature dumping at {upper}. COGS this far above band "
                        f"either compresses margin or pushes retail past willingness to pay."
                    ),
                )
            )
        else:
            findings.append(
                Finding(
                    check="cogs_delta",
                    severity=PASS,
                    scope=label,
                    message=f"Build-up is healthy: {detail}.",
                )
            )

        if lo_r is not None and hi_r is not None and cogs_delta > 0:
            multiplier = (hi_r - lo_r) / cogs_delta
            mdetail = f"${hi_r - lo_r:,.0f} retail on ${cogs_delta:,.0f} COGS = {multiplier:.1f}x"
            if multiplier < standards.VALUE_MULTIPLIER_MIN:
                findings.append(
                    Finding(
                        check="value_multiplier",
                        severity=FAIL,
                        scope=label,
                        message=f"Value multiplier below {standards.VALUE_MULTIPLIER_MIN:.0f}x: {mdetail}.",
                        action=(
                            "The COGS added is not earning its retail. Shift the spend "
                            "toward high-multiplier features — legs, cover depth, welt, "
                            "power ports — or raise the step-up price."
                        ),
                    )
                )
            elif multiplier >= standards.VALUE_MULTIPLIER_STRONG:
                findings.append(
                    Finding(
                        check="value_multiplier",
                        severity=PASS,
                        scope=label,
                        message=f"Strong value multiplier: {mdetail}.",
                    )
                )
            else:
                findings.append(
                    Finding(
                        check="value_multiplier",
                        severity=PASS,
                        scope=label,
                        message=f"Acceptable value multiplier: {mdetail}.",
                    )
                )
    return findings


ALL_CHECKS = (
    check_tier_coverage,
    check_tier_price_fit,
    check_step_ups,
    check_margin_bands,
    check_margin_monotonic,
    check_cogs_deltas,
    check_cannibalization,
    check_cover_depth,
    check_gravity_points,
)


def run_audit(skus: list[Sku]) -> list[Finding]:
    """Run every check and return findings, worst first."""
    findings: list[Finding] = []
    for check in ALL_CHECKS:
        findings.extend(check(skus))
    findings.sort(key=lambda f: (SEVERITY_ORDER[f.severity], f.check, f.scope))
    return findings


def summarize(findings: list[Finding]) -> dict:
    counts = {PASS: 0, FLAG: 0, FAIL: 0}
    for f in findings:
        counts[f.severity] += 1
    if counts[FAIL]:
        verdict = "REJECTED"
    elif counts[FLAG]:
        verdict = "APPROVED WITH CONDITIONS"
    else:
        verdict = "APPROVED"
    return {"verdict": verdict, "counts": counts}
