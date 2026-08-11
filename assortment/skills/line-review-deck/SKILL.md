---
name: line-review-deck
description: "Build the line review presentation from an assortment audit — tier ladder, margin summary, findings, and recommendations as a .pptx. Use when someone asks for a line review deck, a buy meeting presentation, an assortment readout, a vendor review deck, 'put this in slides', 'deck for the line review', or wants audit results turned into something presentable to leadership. Trigger on: line review, buy meeting, assortment readout, review deck, vendor review, merchandising presentation, slides for the line, present this assortment."
metadata:
  author: james-farmer
  version: '1.0'
  category: assortment, merchandise, presentation
---

# Line Review Deck

Turns audit output into slides. This skill supplies the structure and the
content rules; the `pptx` skill builds the file.

## Procedure

**1. Generate the audit as JSON.**

```
python3 scripts/ladder_audit.py --skus line.csv --format json > audit.json
python3 scripts/margin_model.py --skus line.csv --format json > margin.json
```

**2. Build the deck with the `pptx` skill**, using the slide plan below and the
numbers from those two files. Do not retype figures — read them from the JSON so
the deck and the audit cannot drift apart.

## Slide plan

| # | Slide | Content |
|---|---|---|
| 1 | Title | Vendor, category, review date, verdict |
| 2 | The ask | What decision this meeting needs to produce |
| 3 | Ladder at a glance | Tier table: SKU count, price range, median, margin %, GM$ |
| 4 | Step-up health | Good→Better and Better→Best gaps vs. target, total spread |
| 5 | Margin | Per-SKU margin, out-of-band SKUs called out, sell-up multiple |
| 6 | Must fix | Every FAIL, with its corrective action |
| 7 | Should fix | Every FLAG, grouped by check |
| 8 | Gaps & recommendations | What to add, in priority order, with target price and spec |
| 9 | Ask, restated | The specific approvals needed and by when |

Drop slides 4–7 that have no content rather than showing an empty section.

## Content rules

- **One idea per slide.** If a slide needs a paragraph, it is two slides.
- **Every finding carries its action.** A slide listing problems without fixes
  wastes the room's time — the audit already produced the actions, use them.
- **Lead with the verdict.** Slide 1 says APPROVED, APPROVED WITH CONDITIONS, or
  REJECTED. Nobody should have to reach slide 6 to learn the answer.
- **Margin dollars alongside rate, always.** Rate alone hides the sell-up case.
- **Name the ask.** A line review that ends without a decision gets repeated.

## Charting

If the deck needs a chart — price ladder, margin by tier, gap analysis — load the
`dataviz` skill first for palette and chart-form guidance. Default to a simple
horizontal bar for the ladder; the tiers are categorical and the prices are
magnitudes.

## Related

Findings come from `gbb-ladder-audit`. Vendor-facing follow-up from the meeting
is `spec-brief`.
