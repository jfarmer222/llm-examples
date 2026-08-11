# Assortment Management Skill Pack

Portable skills for furniture assortment work: line sheet intake, GBB ladder
auditing, margin modeling, vendor spec briefs, and line review decks.

Built to run in Claude Code today and load into [OpenWork](https://github.com/different-ai/openwork)
or any MCP-compatible agent without modification — the skills are plain
`SKILL.md` + scripts, which is the format both use.

## Why this rather than a fork of OpenWork

OpenWork's value is its skill/plugin format and the MCP endpoint that exposes it
to Claude Code, Cursor, and Codex alike. The merchandising logic lives in the
skills, not in the desktop app. So the leverage is here. Forking the app is a
distribution decision, not a capability one — see the note at the bottom.

## Layout

```
assortment/
  lib/
    standards.py   canonical price bands, margin bands, step-up rules, COGS benchmarks
    skus.py        SKU record, header aliasing, CSV load/dump
    audit.py       the deterministic ladder checks
  scripts/
    normalize_linesheet.py   vendor sheet  -> canonical CSV
    ladder_audit.py          canonical CSV -> findings
    margin_model.py          cost/retail/margin math
  skills/          five SKILL.md files
  examples/        a sample vendor sheet with deliberate problems
  tests/           39 unit tests
```

**Stdlib only.** No pip install, nothing to provision. XLSX, PDF, and PPTX work
is delegated to the `xlsx`, `pdf`, and `pptx` skills, which carry their own
tooling.

## Quick start

```bash
cd assortment

# 1. See how a vendor's headers map before trusting anything
python3 scripts/normalize_linesheet.py --input examples/vendor_linesheet_raw.csv --inspect

# 2. Normalize
python3 scripts/normalize_linesheet.py \
    --input examples/vendor_linesheet_raw.csv --output line.csv

# 3. Audit the ladder
python3 scripts/ladder_audit.py --skus line.csv

# 4. Margin questions
python3 scripts/margin_model.py --category sofa --tier Better --cogs 520
python3 scripts/margin_model.py --skus line.csv

# tests
python3 -m unittest discover -s tests
```

The shipped example fails on purpose — a below-floor margin, a compressed
Better→Best step-up, and a Best SKU priced under its band — so you can see what
the output looks like when something is actually wrong.

## Where the numbers come from

Every threshold lives in `lib/standards.py` and is sourced from the
`furniture-product-engineering` skill's references (`cost-architecture.md`,
`upholstery.md`): category price bands, margin bands by tier, step-up bands,
COGS delta bands, the value multiplier test, cover count guidance, price gravity
points, and the per-feature COGS benchmark table.

Nothing is restated in a second place. To change a threshold, change it there.

**One conflict, resolved deliberately:** the source says "maintain at least 35%
retail gaps between tiers" but also gives Better→Best a 30–50% band. The
per-pair band is the more specific rule and governs the verdict; the 35% general
floor is reported alongside it as context. See the note on `MIN_TIER_GAP`.

## Judgment vs. arithmetic

The scripts do arithmetic only — no inference, no LLM in the loop. They produce
PASS / FLAG / FAIL findings, and every FLAG or FAIL is required by code to carry
a specific corrective action.

The judgment calls stay with the skill layer and the merchant: whether a design
can be built inside its implied cost, which gap to fill first, whether a step-up
is actually perceptible on the floor, and what the RSA sell story is. That split
is deliberate — thresholds are reproducible, taste is not.

## Using these in OpenWork

Each directory under `skills/` is already OpenWork plugin-shaped
(`SKILL.md` with `name` + `description` frontmatter). To publish them to a team,
point OpenWork's plugin loader at `assortment/skills/` and the scripts alongside
it. Forking OpenWork itself is only necessary if you need to change how the
desktop app behaves — distribution to non-technical merchants is the usual
reason, and the fork's `/ee` directory is Fair Source licensed, not MIT, so read
those terms before shipping anything commercial.

## Adding a category

Standards exist for `sofa`, `sectional`, `recliner`, and `mattress`. Anything
else raises rather than silently defaulting. To add one, add its entry to
`PRICE_BANDS`, `MARGIN_BANDS`, and `COGS_DELTA_BANDS` together — the test suite
asserts those three stay in sync.
