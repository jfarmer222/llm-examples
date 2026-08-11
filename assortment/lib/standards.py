"""Canonical merchandising standards for assortment analysis.

Single source of truth for price architecture, margin bands, step-up rules, and
COGS benchmarks. Every script in this pack reads its thresholds from here so a
number is never restated in two places.

Source: furniture-product-engineering skill references
(references/cost-architecture.md, references/upholstery.md). These are
directional mid-market targets, not vendor-specific contract terms.
"""

from __future__ import annotations

# --- Tiers -----------------------------------------------------------------

GOOD = "Good"
BETTER = "Better"
BEST = "Best"

TIERS = (GOOD, BETTER, BEST)

#: Tier ordering used for monotonicity checks. Higher index = higher tier.
TIER_ORDER = {tier: i for i, tier in enumerate(TIERS)}


# --- Retail price architecture ---------------------------------------------

#: category -> tier -> (low, high) retail band in dollars.
#: cost-architecture.md "Category-Specific Price Architecture".
PRICE_BANDS = {
    "sofa": {GOOD: (599, 899), BETTER: (899, 1399), BEST: (1399, 1999)},
    "sectional": {GOOD: (999, 1499), BETTER: (1499, 2199), BEST: (2199, 3499)},
    "recliner": {GOOD: (399, 599), BETTER: (599, 999), BEST: (999, 1799)},
    "mattress": {GOOD: (399, 699), BETTER: (699, 1299), BEST: (1299, 2499)},
}

#: category -> tier -> (low, high) gross margin rate as a fraction.
#: cost-architecture.md "Target Margin Bands".
MARGIN_BANDS = {
    "sofa": {GOOD: (0.48, 0.52), BETTER: (0.50, 0.54), BEST: (0.52, 0.58)},
    "sectional": {GOOD: (0.48, 0.52), BETTER: (0.50, 0.54), BEST: (0.52, 0.58)},
    "recliner": {GOOD: (0.48, 0.52), BETTER: (0.50, 0.55), BEST: (0.53, 0.60)},
    "mattress": {GOOD: (0.50, 0.55), BETTER: (0.52, 0.58), BEST: (0.55, 0.65)},
}

#: Retail price points with gravitational pull. Pricing off these points wastes
#: margin without changing the consumer's mental category.
GRAVITY_POINTS = (
    499,
    599,
    699,
    799,
    899,
    999,
    1099,
    1199,
    1299,
    1499,
    1599,
    1799,
    1999,
    2199,
    2499,
    2999,
    3499,
)


# --- Step-up rules ----------------------------------------------------------

#: Retail step-up between adjacent tiers, as a fraction of the lower tier price.
STEP_UP_BANDS = {
    (GOOD, BETTER): (0.35, 0.55),
    (BETTER, BEST): (0.30, 0.50),
}

#: Total Good -> Best spread. "Should roughly double the opening price."
TOTAL_SPREAD_BAND = (0.80, 1.25)

#: General cross-tier floor from cost-architecture.md Mistake 4 ("maintain at
#: least 35% retail gaps between tiers"). Note this is stricter than the
#: Better->Best band above, which allows 30%. The per-pair band in
#: STEP_UP_BANDS is the more specific rule and governs the audit verdict;
#: this constant is reported alongside it as context.
MIN_TIER_GAP = 0.35

#: Two SKUs in different tiers priced within this fraction of each other are
#: competing with each other rather than laddering.
CANNIBALIZATION_THRESHOLD = 0.10

#: category -> (Good->Better, Better->Best) healthy landed COGS delta in dollars.
COGS_DELTA_BANDS = {
    "sofa": ((80, 150), (100, 200)),
    "sectional": ((80, 150), (100, 200)),
    "recliner": ((60, 120), (80, 180)),
    "mattress": ((50, 100), (80, 160)),
}


# --- Value multiplier -------------------------------------------------------

#: For every $1 of COGS added between tiers, the consumer should perceive
#: $2-3 of additional retail value.
VALUE_MULTIPLIER_MIN = 2.0
VALUE_MULTIPLIER_STRONG = 3.0

#: Low-COGS, high-visibility features. These sell the step-up.
HIGH_MULTIPLIER_FEATURES = (
    "leg upgrade",
    "base upgrade",
    "cover depth",
    "fabric depth",
    "usb port",
    "power port",
    "contrast welt",
    "detail stitching",
    "nailhead",
)

#: Features the consumer can feel but that carry real COGS.
MODERATE_MULTIPLIER_FEATURES = (
    "seat cushion",
    "foam upgrade",
    "hr foam",
    "suspension",
    "pocketed coil",
    "power mechanism",
    "memory foam",
    "gel layer",
)

#: Invisible to the consumer. Necessary for durability, useless for sell-up.
LOW_MULTIPLIER_FEATURES = (
    "frame material",
    "kiln-dried",
    "joinery",
    "dowel",
    "mortise",
    "internal reinforcement",
)


# --- Cover depth ------------------------------------------------------------

#: tier -> (min, max) cover count. None = open, but only via custom-order
#: programs that shift inventory risk off the retailer.
COVER_COUNTS = {
    GOOD: (3, 5),
    BETTER: (6, 12),
    BEST: (8, None),
}


# --- Feature COGS benchmarks ------------------------------------------------

#: Directional manufactured-cost adders. upholstery.md section 8.
#: feature key -> (low, high, unit)
FEATURE_COGS = {
    "arm_rolled_to_pillowtop": (20, 35, "pair"),
    "arm_track_to_english": (25, 45, "pair"),
    "seat_poly_to_hr_foam": (10, 20, "seat"),
    "seat_hr_foam_to_down_blend": (30, 55, "seat"),
    "seat_foam_to_pocketed_coil": (30, 50, "seat"),
    "susp_sinuous_to_pocketed_coil": (20, 40, "section"),
    "susp_sinuous_to_8way": (50, 100, "section"),
    "back_tight_to_loose_pillow": (15, 30, "pillow"),
    "frame_engineered_to_hardwood": (20, 40, "frame"),
    "joinery_staple_to_dowel": (10, 20, "frame"),
    "joinery_dowel_to_mortise": (15, 30, "frame"),
    "leg_plastic_to_wood": (12, 28, "set of 4"),
    "leg_wood_to_metal": (16, 40, "set of 4"),
    "contrast_welt": (8, 15, "piece"),
    "nailhead_trim": (15, 35, "piece"),
    "usb_power_port": (8, 15, "port"),
}


# --- Stacking priority ------------------------------------------------------

#: What to change first when stepping a product up a tier. Order matters:
#: a Better tier whose only upgrades come from the bottom of this list is the
#: "Indistinguishable Better" failure.
STACKING_PRIORITY = (
    "Seat cushion",
    "Cover depth & construction",
    "Arm profile or detail",
    "Suspension system",
    "Frame & joinery",
    "Legs & details",
)

#: Positions 1-3 are consumer-perceptible. A tier step-up must include at least
#: one of these to be perceived.
PERCEPTIBLE_STACK_DEPTH = 3


# --- Helpers ----------------------------------------------------------------


def normalize_category(raw: str) -> str:
    """Map a free-text category to a key in PRICE_BANDS.

    Raises ValueError if the category is not one we hold standards for, rather
    than silently defaulting — auditing a loveseat against sofa bands would
    produce confident nonsense.
    """
    if not raw:
        raise ValueError("category is required")
    text = raw.strip().lower()
    aliases = {
        "sofa": "sofa",
        "couch": "sofa",
        "stationary": "sofa",
        "stationary upholstery": "sofa",
        "sectional": "sectional",
        "modular": "sectional",
        "recliner": "recliner",
        "motion": "recliner",
        "reclining sofa": "recliner",
        "glider": "recliner",
        "mattress": "mattress",
        "bed": "mattress",
    }
    if text in aliases:
        return aliases[text]
    # Longest alias first: "reclining sofa" must match "reclining sofa",
    # not the "sofa" substring it also contains.
    for alias in sorted(aliases, key=len, reverse=True):
        if alias in text:
            return aliases[alias]
    raise ValueError(f"unknown category {raw!r}; known categories: {', '.join(sorted(PRICE_BANDS))}")


def normalize_tier(raw: str) -> str:
    """Map free-text tier to Good/Better/Best."""
    if not raw:
        raise ValueError("tier is required")
    text = raw.strip().lower()
    for tier in TIERS:
        if text == tier.lower():
            return tier
    if text.startswith("go"):
        return GOOD
    if text.startswith("bet"):
        return BETTER
    if text.startswith("bes"):
        return BEST
    raise ValueError(f"unknown tier {raw!r}; expected one of {', '.join(TIERS)}")


def nearest_gravity_point(price: float) -> int:
    """Return the gravity price point closest to `price`."""
    return min(GRAVITY_POINTS, key=lambda p: abs(p - price))


def gravity_point_at_or_above(price: float) -> int:
    """Lowest gravity point >= `price`.

    Used when a price must clear a threshold — snapping to the *nearest* point
    can land below the number you had to beat, which is advice that fixes
    nothing. Falls back to the required price itself if it exceeds the grid.
    """
    above = [p for p in GRAVITY_POINTS if p >= price]
    return above[0] if above else int(round(price))


def allowable_cogs(retail: float, margin_rate: float) -> float:
    """Total landed COGS budget implied by a retail price and target margin."""
    if not 0 <= margin_rate < 1:
        raise ValueError(f"margin_rate must be in [0, 1), got {margin_rate}")
    return retail * (1 - margin_rate)


def required_retail(cogs: float, margin_rate: float) -> float:
    """Retail price needed to hit `margin_rate` on a known landed COGS."""
    if not 0 <= margin_rate < 1:
        raise ValueError(f"margin_rate must be in [0, 1), got {margin_rate}")
    return cogs / (1 - margin_rate)


def margin_rate(retail: float, cogs: float) -> float:
    """Realized gross margin rate."""
    if retail <= 0:
        raise ValueError("retail must be positive")
    return (retail - cogs) / retail


def margin_dollars(retail: float, cogs: float) -> float:
    """Realized gross margin dollars."""
    return retail - cogs
