---
name: linesheet-intake
description: "Turn a vendor line sheet into a normalized SKU table ready for assortment analysis. Use this whenever someone hands over a vendor line sheet, price list, quote sheet, or product workbook in CSV, XLSX, or PDF form and wants it cleaned up, standardized, or loaded for review — including 'normalize this line sheet', 'parse this vendor file', 'get this into a table', 'what did the vendor send us', or as the first step before any GBB ladder audit or margin analysis. Trigger on: line sheet, linesheet, vendor file, price list, quote sheet, product workbook, SKU list, item master, vendor submission."
metadata:
  author: james-farmer
  version: '1.0'
  category: assortment, merchandise, intake
---

# Line Sheet Intake

Vendor line sheets arrive in whatever shape the vendor felt like. This skill
normalizes them into one schema so every downstream analysis reads the same
columns.

## Canonical schema

`sku, vendor, style_no, category, tier, retail, cogs, freight, cover_count,
frame, suspension, foam, cover, notes`

`cogs` is the vendor's unit cost before freight. `freight` is per-unit inbound.
Margin is always figured on **landed** cost (`cogs + freight`) — never on FOB.

## Procedure

**1. Get the file to CSV.**

| Source | How |
|---|---|
| `.csv` / `.tsv` | Use directly. |
| `.xlsx` / `.xls` | Use the `xlsx` skill to read the sheet and write it out as CSV. |
| `.pdf` | Use the `pdf` skill to extract the table, then write CSV. |

Do not hand-transcribe a line sheet. Transcription errors in cost data
propagate straight into margin decisions.

**2. Inspect the mapping before trusting it.**

```
python3 scripts/normalize_linesheet.py --input vendor.csv --inspect
```

This prints which raw headers mapped to which canonical column, which were
ignored, and how many rows parsed. Read it. If a cost or price column landed in
`UNMAPPED`, add an alias to `HEADER_ALIASES` in `lib/skus.py` and re-run —
do not proceed with a silently missing cost column.

**3. Write the normalized file.**

```
python3 scripts/normalize_linesheet.py --input vendor.csv --output line.csv
```

Add `--category sofa` or `--tier Better` when the sheet omits those columns
entirely and the whole file shares one value.

**4. Report what came back.** State the row count, the rejected rows and why,
and any column that did not map. Rejected rows are not dropped quietly — they
are listed so the buyer can chase the vendor.

## Categories

Standards exist for `sofa`, `sectional`, `recliner`, and `mattress`. Anything
else raises rather than guessing — auditing a dining chair against sofa price
bands would produce confident nonsense. To add a category, add its price band,
margin band, and COGS delta band to `lib/standards.py` together.

## What this skill does not do

It does not judge the product. It produces a clean table. Construction quality
and tier fit are the job of `gbb-ladder-audit` and the
`upholstery-design-engineer` skill.

## Next step

Hand the normalized CSV to `gbb-ladder-audit`.
