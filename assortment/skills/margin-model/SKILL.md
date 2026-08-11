---
name: margin-model
description: "Work out landed cost envelopes, required retail, gross margin rate and dollars, and tier step-up economics for furniture SKUs. Use when someone asks 'what can I pay for this', 'what should this retail at', 'what's my margin', 'can we hit 52 at this cost', 'the vendor quoted X — does it work', 'what does this do to margin dollars', or when pricing a SKU into a tier. Trigger on: margin, GM%, gross margin, landed cost, COGS, FOB, retail price, markup, price point, margin dollars, cost envelope, what can I pay, vendor quote, repricing."
metadata:
  author: james-farmer
  version: '1.0'
  category: assortment, merchandise, pricing
---

# Margin Model

Three modes. All read target margin bands from `lib/standards.py`.

## Backward — from a retail price to a cost envelope

"We want to hit $1,199 in Better. What can I pay?"

```
python3 scripts/margin_model.py --category sofa --tier Better --retail 1199 --freight 45
```

Returns the landed COGS envelope for the tier's margin band, the max FOB after
freight, and the gross margin dollars at each end. This is the number you take
into the negotiation.

## Forward — from a vendor's cost to a required retail

"They quoted $520 landed. Where does that price?"

```
python3 scripts/margin_model.py --category sofa --tier Better --cogs 520
```

Returns the retail needed at each end of the margin band, a suggested price
snapped **up** to the nearest gravity point (never down — snapping down can land
under the margin floor you were trying to clear), and whether that price fits
the tier's band.

When the required retail falls outside the tier band, there are three moves and
the script names them: negotiate the cost down, accept a lower margin to hold
the price point, or move the SKU to the adjacent tier. Pick one deliberately —
this is a merchant decision, not an arithmetic one.

## Ladder — margin across a whole line

```
python3 scripts/margin_model.py --skus line.csv
```

Per-SKU margin with out-of-band SKUs marked `<<`, tier averages, and the
sell-up multiple: how many Good sales it takes to equal one Best sale in margin
dollars. That multiple is the case for the ladder. Around 2x is healthy.

## Rules that hold regardless of mode

- **Margin is figured on landed cost.** `cogs + freight`. FOB margin is fiction
  and overstates every tier.
- **Margin rate never decreases up the ladder.** If Best carries a lower rate
  than Better, either the retail is too low or the cost is too high.
- **Price at gravity points.** $1,199 rather than $1,150 — the consumer's mental
  category is "around twelve hundred" either way, so the $49 is free. Off-grid
  prices are margin given away.
- **Margin dollars, not just rate.** A 54% Best that turns half as fast as a 52%
  Better earns less per square foot per month. Always ask about turn before
  celebrating a rate.

## Relationship to other skills

`gbb-ladder-audit` runs these same margin checks across a full ladder and adds
tier-structure findings. Use this skill for single-SKU questions and negotiation
prep; use the audit for line reviews.
