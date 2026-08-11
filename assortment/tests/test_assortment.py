"""Tests for the assortment skill pack. Stdlib unittest, no dependencies.

python3 -m unittest discover -s tests -v      (from assortment/)
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib import audit, standards
from lib.skus import Sku, dump_csv, load_csv, map_header, parse_money


class TestStandards(unittest.TestCase):
    def test_category_aliases(self):
        self.assertEqual(standards.normalize_category("Stationary Sofa"), "sofa")
        self.assertEqual(standards.normalize_category("SECTIONAL"), "sectional")
        self.assertEqual(standards.normalize_category("Queen Mattress"), "mattress")

    def test_longest_alias_wins(self):
        # "reclining sofa" contains "sofa"; the more specific alias must win.
        self.assertEqual(standards.normalize_category("reclining sofa"), "recliner")

    def test_unknown_category_raises(self):
        # Silently defaulting would audit the SKU against the wrong bands.
        with self.assertRaises(ValueError):
            standards.normalize_category("dining chair")
        with self.assertRaises(ValueError):
            standards.normalize_category("")

    def test_tier_aliases(self):
        self.assertEqual(standards.normalize_tier("good"), standards.GOOD)
        self.assertEqual(standards.normalize_tier("BETTER"), standards.BETTER)
        self.assertEqual(standards.normalize_tier("Best"), standards.BEST)
        with self.assertRaises(ValueError):
            standards.normalize_tier("premium")

    def test_margin_round_trip(self):
        retail = standards.required_retail(520, 0.52)
        self.assertAlmostEqual(standards.margin_rate(retail, 520), 0.52, places=6)
        self.assertAlmostEqual(standards.allowable_cogs(retail, 0.52), 520, places=6)

    def test_margin_rate_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            standards.allowable_cogs(1000, 1.0)
        with self.assertRaises(ValueError):
            standards.margin_rate(0, 100)

    def test_gravity_at_or_above_never_undershoots(self):
        for target in (700, 712, 1040, 1200, 2500):
            self.assertGreaterEqual(standards.gravity_point_at_or_above(target), target)

    def test_gravity_at_or_above_falls_back_past_grid(self):
        self.assertEqual(standards.gravity_point_at_or_above(99_000), 99_000)

    def test_nearest_gravity_point(self):
        self.assertEqual(standards.nearest_gravity_point(1049), 999)
        self.assertEqual(standards.nearest_gravity_point(1199), 1199)

    def test_every_category_has_matching_band_keys(self):
        self.assertEqual(set(standards.PRICE_BANDS), set(standards.MARGIN_BANDS))
        self.assertEqual(set(standards.PRICE_BANDS), set(standards.COGS_DELTA_BANDS))
        for category, tiers in standards.PRICE_BANDS.items():
            self.assertEqual(set(tiers), set(standards.TIERS), category)

    def test_margin_bands_never_decrease_up_the_ladder(self):
        # The standards themselves must obey the rule the audit enforces.
        for category, tiers in standards.MARGIN_BANDS.items():
            good, better, best = (tiers[t] for t in standards.TIERS)
            self.assertLessEqual(good[0], better[0], category)
            self.assertLessEqual(better[0], best[0], category)


class TestParsing(unittest.TestCase):
    def test_parse_money_formats(self):
        self.assertEqual(parse_money("$1,199.00"), 1199.0)
        self.assertEqual(parse_money("1199"), 1199.0)
        self.assertEqual(parse_money(1199), 1199.0)
        self.assertEqual(parse_money("  $799 "), 799.0)

    def test_parse_money_missing_is_none_not_zero(self):
        # A SKU with no cost is an unknown to chase, not a free product.
        for blank in ("", "   ", "N/A", "TBD", "-", None):
            self.assertIsNone(parse_money(blank), blank)

    def test_parse_money_garbage_is_none(self):
        self.assertIsNone(parse_money("call for pricing"))

    def test_header_aliases(self):
        self.assertEqual(map_header("Item #"), "sku")
        self.assertEqual(map_header("MSRP"), "retail")
        self.assertEqual(map_header("FOB Cost"), "cogs")
        self.assertEqual(map_header("Fabric Options"), "cover_count")
        self.assertIsNone(map_header("Ship Week"))


class TestSku(unittest.TestCase):
    def _sku(self, **kw):
        base = dict(sku="X", category="sofa", retail=999.0, tier="Better", cogs=450.0, freight=50.0)
        base.update(kw)
        return Sku(**base)

    def test_landed_cogs_includes_freight(self):
        self.assertEqual(self._sku().landed_cogs, 500.0)

    def test_margin_uses_landed_not_fob(self):
        self.assertAlmostEqual(self._sku().margin_rate, (999 - 500) / 999)
        self.assertAlmostEqual(self._sku().margin_dollars, 499.0)

    def test_missing_cost_yields_none_margin(self):
        sku = self._sku(cogs=None)
        self.assertIsNone(sku.landed_cogs)
        self.assertIsNone(sku.margin_rate)

    def test_nonpositive_retail_rejected(self):
        with self.assertRaises(ValueError):
            self._sku(retail=0)

    def test_csv_round_trip(self):
        import tempfile

        skus = [self._sku(sku="A"), self._sku(sku="B", tier="Best", retail=1599.0)]
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as fh:
            fh.write(dump_csv(skus))
            path = fh.name
        loaded, errors = load_csv(path)
        self.assertEqual(errors, [])
        self.assertEqual([s.sku for s in loaded], ["A", "B"])
        self.assertEqual(loaded[1].retail, 1599.0)
        self.assertEqual(loaded[0].landed_cogs, 500.0)


class TestFinding(unittest.TestCase):
    def test_flag_requires_action(self):
        with self.assertRaises(ValueError):
            audit.Finding(check="c", severity=audit.FLAG, scope="s", message="m")

    def test_pass_needs_no_action(self):
        audit.Finding(check="c", severity=audit.PASS, scope="s", message="m")

    def test_every_finding_from_a_real_audit_carries_an_action(self):
        findings = audit.run_audit(_ladder())
        for f in findings:
            if f.severity in (audit.FLAG, audit.FAIL):
                self.assertTrue(f.action, f"{f.check}/{f.scope} has no action")


def _sku(name, tier, retail, cogs, **kw):
    return Sku(sku=name, category="sofa", tier=tier, retail=retail, cogs=cogs, **kw)


def _ladder():
    """A three-tier sofa ladder that clears every check.

    Tuned deliberately: all prices on gravity points, step-ups of 47% and 36%,
    COGS deltas of $143 and $185 (both in band), margins rising 48% -> 54% -> 55%.
    Tests below mutate a copy of this to trip one check at a time.
    """
    return [
        _sku("G1", "Good", 799, 415, cover_count=4),
        _sku("G2", "Good", 899, 460, cover_count=5),
        _sku("B1", "Better", 1199, 560, cover_count=8),
        _sku("B2", "Better", 1299, 600, cover_count=9),
        _sku("X1", "Best", 1599, 730, cover_count=10),
        _sku("X2", "Best", 1799, 800, cover_count=11),
    ]


def _severities(findings, check, scope=None):
    return [f.severity for f in findings if f.check == check and (scope is None or f.scope == scope)]


class TestChecks(unittest.TestCase):
    def test_healthy_ladder_has_no_failures(self):
        findings = audit.run_audit(_ladder())
        fails = [f for f in findings if f.severity == audit.FAIL]
        self.assertEqual(fails, [], [f"{f.check}: {f.message}" for f in fails])
        self.assertEqual(audit.summarize(findings)["verdict"], "APPROVED")

    def test_tier_price_fit_catches_out_of_band(self):
        skus = _ladder()
        skus.append(_sku("BAD", "Best", 1299, 600))  # Best band starts at 1399
        self.assertIn(audit.FAIL, _severities(audit.run_audit(skus), "tier_price_fit", "BAD"))

    def test_untiered_sku_is_flagged(self):
        skus = _ladder()
        skus.append(Sku(sku="NOTIER", category="sofa", retail=999, cogs=480))
        self.assertIn(audit.FLAG, _severities(audit.run_audit(skus), "tier_price_fit", "NOTIER"))

    def test_empty_tier_fails(self):
        skus = [s for s in _ladder() if s.tier != "Best"]
        self.assertIn(audit.FAIL, _severities(audit.run_audit(skus), "tier_coverage", "Best"))

    def test_single_sku_tier_flags(self):
        skus = [s for s in _ladder() if s.sku != "X2"]
        self.assertIn(audit.FLAG, _severities(audit.run_audit(skus), "tier_coverage", "Best"))

    def test_compressed_step_up_fails(self):
        skus = [
            _sku("G1", "Good", 799, 415),
            _sku("G2", "Good", 849, 440),
            _sku("B1", "Better", 899, 450),
            _sku("B2", "Better", 949, 470),
            _sku("X1", "Best", 1499, 690),
            _sku("X2", "Best", 1599, 740),
        ]
        self.assertIn(audit.FAIL, _severities(audit.run_audit(skus), "step_up", "Good -> Better"))

    def test_margin_below_floor_fails(self):
        skus = _ladder()
        skus.append(_sku("THIN", "Better", 999, 700))  # ~30% margin
        self.assertIn(audit.FAIL, _severities(audit.run_audit(skus), "margin_band", "THIN"))

    def test_missing_cost_flags_rather_than_passing_silently(self):
        skus = _ladder()
        skus.append(_sku("NOCOST", "Better", 1199, None))
        self.assertIn(audit.FLAG, _severities(audit.run_audit(skus), "margin_band", "NOCOST"))

    def test_margin_inversion_fails(self):
        skus = [
            _sku("G1", "Good", 799, 380),
            _sku("G2", "Good", 899, 430),
            # Better priced up but bought badly: margin rate drops.
            _sku("B1", "Better", 1199, 660),
            _sku("B2", "Better", 1299, 720),
            _sku("X1", "Best", 1799, 810),
            _sku("X2", "Best", 1899, 850),
        ]
        self.assertIn(
            audit.FAIL, _severities(audit.run_audit(skus), "margin_monotonic", "Good -> Better")
        )

    def test_cannibalization_flags_cross_tier_collision(self):
        skus = _ladder()
        skus.append(_sku("CLASH", "Best", 1399, 640))  # sits on Better's B2 at 1299
        findings = audit.run_audit(skus)
        self.assertTrue(any(f.check == "cannibalization" and f.severity == audit.FLAG for f in findings))

    def test_cover_sprawl_flags(self):
        skus = _ladder()
        skus.append(_sku("SPRAWL", "Better", 1199, 570, cover_count=30))
        self.assertIn(audit.FLAG, _severities(audit.run_audit(skus), "cover_depth", "SPRAWL"))

    def test_off_grid_price_flags(self):
        skus = _ladder()
        skus.append(_sku("ODD", "Better", 1049, 500))
        self.assertIn(audit.FLAG, _severities(audit.run_audit(skus), "gravity_point", "ODD"))

    def test_no_cogs_step_up_fails(self):
        skus = [
            _sku("G1", "Good", 799, 415),
            _sku("G2", "Good", 899, 460),
            # Better costs the same as Good — nothing funds the step-up.
            _sku("B1", "Better", 1199, 415),
            _sku("B2", "Better", 1299, 460),
            _sku("X1", "Best", 1799, 810),
            _sku("X2", "Best", 1899, 850),
        ]
        self.assertIn(audit.FAIL, _severities(audit.run_audit(skus), "cogs_delta", "Good -> Better"))

    def test_cogs_delta_skipped_across_mixed_categories(self):
        # Deltas across a sofa and a mattress would be meaningless.
        skus = _ladder() + [Sku(sku="M1", category="mattress", tier="Good", retail=599, cogs=280)]
        findings = audit.run_audit(skus)
        self.assertEqual([f for f in findings if f.check == "cogs_delta"], [])

    def test_summarize_verdicts(self):
        self.assertEqual(
            audit.summarize([audit.Finding("c", audit.PASS, "s", "m")])["verdict"], "APPROVED"
        )
        self.assertEqual(
            audit.summarize([audit.Finding("c", audit.FLAG, "s", "m", "a")])["verdict"],
            "APPROVED WITH CONDITIONS",
        )
        self.assertEqual(
            audit.summarize([audit.Finding("c", audit.FAIL, "s", "m", "a")])["verdict"], "REJECTED"
        )


class TestSampleData(unittest.TestCase):
    """The shipped example must stay runnable — it is the pack's demo."""

    def test_sample_loads_and_audits(self):
        path = Path(__file__).resolve().parent.parent / "examples" / "sample_linesheet.csv"
        skus, errors = load_csv(str(path))
        self.assertEqual(errors, [])
        self.assertEqual(len(skus), 6)
        findings = audit.run_audit(skus)
        self.assertTrue(any(f.severity == audit.FAIL for f in findings))


if __name__ == "__main__":
    unittest.main()
