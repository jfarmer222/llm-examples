---
name: gbb-ladder-audit
description: "Audit a Good/Better/Best price ladder for tier fit, step-up health, margin, cannibalization, cover depth, and price-point discipline. ALWAYS use this skill when reviewing an assortment or line for tier structure — 'audit this ladder', 'is our GBB right', 'where are the gaps', 'does this line ladder properly', 'are these SKUs cannibalizing', 'is the step-up big enough', 'review this assortment', line review prep, or vendor line evaluation. Trigger on: GBB, good better best, price ladder, tier structure, assortment audit, step-up, price gap, cannibalization, assortment gap, line review, tier assignment, price architecture."
metadata:
  author: james-farmer
  version: '1.0'
  category: assortment, merchandise, gbb
---

# GBB Ladder Audit

Runs the deterministic checks on a price ladder, then applies merchant judgment
to the results. The arithmetic is the script's job. The judgment is yours.

## Run the script first

```
python3 scripts/ladder_audit.py --skus line.csv
python3 scripts/ladder_audit.py --skus line.csv --severity FLAG   # hide passes
python3 scripts/ladder_audit.py --skus line.csv --format json      # for the deck
```

Input is a normalized CSV from `linesheet-intake`. Exit code is 1 when any
check FAILs, 0 otherwise.

Do not restate thresholds from memory. Every number lives in `lib/standards.py`,
sourced from the `furniture-product-engineering` references.

## What gets checked

| Check | Fails when |
|---|---|
| `tier_coverage` | A tier is empty |
| `tier_price_fit` | A SKU is priced outside the band for the tier it claims |
| `step_up` | The retail gap between tiers is below the band for that pair |
| `margin_band` | Realized margin is under the tier floor |
| `margin_monotonic` | Margin rate falls as you climb the ladder |
| `cogs_delta` | Nothing funds the step-up, or the build-up is out of band |
| `value_multiplier` | Under 2x retail earned per $1 of COGS added |
| `cannibalization` | Cross-tier SKUs priced within 10% of each other |
| `cover_depth` | Cover count is thin at Good or sprawling at Better |
| `gravity_point` | Retail is off the price points consumers anchor to |

Every FLAG and FAIL carries a specific corrective action. That is enforced in
code — a finding without an action raises.

## Then apply judgment

The script cannot answer these. You must:

**Can the visual design be built inside the implied COGS?** Take the landed cost
from the audit and ask whether the silhouette, detail count, and cover spec are
manufacturable at that number. If not, the finding is *Visual Promise Exceeds
Construction Budget* — reprice up or simplify the design. For construction
thresholds (frame, suspension, foam, fabric), delegate to the
`upholstery-design-engineer` skill rather than restating specs here.

**Which gap gets filled first?** The script reports gaps; it does not rank them.
Rank by traffic and margin dollars, not by count.

**Is the step-up perceptible?** COGS delta in band is necessary but not
sufficient. Check *where* the money went. The stacking priority in
`standards.STACKING_PRIORITY` is ordered by what the consumer notices — seat
cushion first, cover depth second, arm third. A Better tier whose entire delta
went into frame and joinery is the *Indistinguishable Better* failure: real cost,
invisible to the shopper. Lead every step-up with at least one of the top three.

**What is the RSA sell story?** Ten seconds, on the floor, no spec sheet. Say
what the customer can see and feel. If no honest story exists, the SKU is
unsellable at that spec — say so.

## Output format

```
GBB LADDER AUDIT — [Vendor / Category]

VERDICT: APPROVED | APPROVED WITH CONDITIONS | REJECTED

TIER SUMMARY
[table from the script]

MUST FIX (FAIL)
- [finding] -> [action]

SHOULD FIX (FLAG)
- [finding] -> [action]

JUDGMENT
- Construction vs. price coherence: [your read]
- Step-up perceptibility: [where the COGS went, and whether it shows]
- Priority gap to fill: [which one, and why first]

RSA SELL STORY BY TIER
Good:   "[10-second floor statement]"
Better: "[what makes the step-up worth it, in what they can feel]"
Best:   "[...]"
```

## Standing rules

- Every rejected SKU gets a replacement spec recommendation — attributes, not
  brand names.
- Every gap gets a recommended fill.
- Margin rate never decreases up the ladder. If it does, the product engineering
  is wrong, not the target.
- Report findings against landed cost. FOB margins are fiction.
