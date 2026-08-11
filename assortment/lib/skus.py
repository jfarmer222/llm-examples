"""Canonical SKU record plus CSV load/save.

The whole pack passes SKUs around in this one shape. `normalize_linesheet.py`
produces it, `ladder_audit.py` and `margin_model.py` consume it.
"""

from __future__ import annotations

import csv
import io
import re
from dataclasses import asdict, dataclass
from typing import Iterable

from . import standards

#: Canonical column order for CSV round-trips.
CANONICAL_COLUMNS = (
    "sku",
    "vendor",
    "style_no",
    "category",
    "tier",
    "retail",
    "cogs",
    "freight",
    "cover_count",
    "frame",
    "suspension",
    "foam",
    "cover",
    "notes",
)

#: Header aliases seen on real vendor line sheets, mapped to canonical names.
#: Keys are compared after lowercasing and stripping non-alphanumerics.
HEADER_ALIASES = {
    "sku": "sku",
    "skunumber": "sku",
    "item": "sku",
    "itemnumber": "sku",
    "model": "sku",
    "description": "sku",
    "vendor": "vendor",
    "supplier": "vendor",
    "mfg": "vendor",
    "manufacturer": "vendor",
    "styleno": "style_no",
    "style": "style_no",
    "stylenumber": "style_no",
    "vendorstyle": "style_no",
    "category": "category",
    "cat": "category",
    "productcategory": "category",
    "type": "category",
    "tier": "tier",
    "gbb": "tier",
    "pricetier": "tier",
    "proposedtier": "tier",
    "retail": "retail",
    "retailprice": "retail",
    "msrp": "retail",
    "map": "retail",
    "sellprice": "retail",
    "cogs": "cogs",
    "cost": "cogs",
    "landedcost": "cogs",
    "unitcost": "cogs",
    "fob": "cogs",
    "fobcost": "cogs",
    "fobprice": "cogs",
    "netcost": "cogs",
    "vendorcost": "cogs",
    "deliveredcost": "cogs",
    "wholesale": "cogs",
    "wholesalecost": "cogs",
    "freight": "freight",
    "shipping": "freight",
    "freightcost": "freight",
    "covercount": "cover_count",
    "covers": "cover_count",
    "fabriccount": "cover_count",
    "fabricoptions": "cover_count",
    "frame": "frame",
    "framematerial": "frame",
    "suspension": "suspension",
    "seatsuspension": "suspension",
    "foam": "foam",
    "cushion": "foam",
    "seatcushion": "foam",
    "cover": "cover",
    "fabric": "cover",
    "coverdescription": "cover",
    "notes": "notes",
    "comments": "notes",
}


def _slug(header: str) -> str:
    return re.sub(r"[^a-z0-9]", "", header.strip().lower())


def map_header(header: str) -> str | None:
    """Map a raw line-sheet header to a canonical column, or None if unknown."""
    return HEADER_ALIASES.get(_slug(header))


_CURRENCY_RE = re.compile(r"[^0-9.\-]")


def parse_money(raw) -> float | None:
    """Parse '$1,199.00', '1199', '1,199' -> 1199.0. Blank -> None.

    Returns None rather than 0.0 for missing values: a SKU with no cost is an
    unknown to be chased with the vendor, not a free product.
    """
    if raw is None:
        return None
    if isinstance(raw, (int, float)):
        return float(raw)
    text = str(raw).strip()
    if not text or text.lower() in {"n/a", "na", "-", "tbd", "?"}:
        return None
    cleaned = _CURRENCY_RE.sub("", text)
    if not cleaned or cleaned in {"-", ".", "-."}:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def parse_int(raw) -> int | None:
    value = parse_money(raw)
    return None if value is None else int(round(value))


@dataclass
class Sku:
    """One product on a line sheet, normalized."""

    sku: str
    category: str
    retail: float
    tier: str | None = None
    vendor: str = ""
    style_no: str = ""
    cogs: float | None = None
    freight: float | None = None
    cover_count: int | None = None
    frame: str = ""
    suspension: str = ""
    foam: str = ""
    cover: str = ""
    notes: str = ""

    def __post_init__(self):
        self.category = standards.normalize_category(self.category)
        if self.tier:
            self.tier = standards.normalize_tier(self.tier)
        if self.retail is None or self.retail <= 0:
            raise ValueError(f"{self.sku}: retail price must be positive")

    @property
    def landed_cogs(self) -> float | None:
        """COGS including freight, which is what margin must be figured on."""
        if self.cogs is None:
            return None
        return self.cogs + (self.freight or 0.0)

    @property
    def margin_rate(self) -> float | None:
        landed = self.landed_cogs
        if landed is None:
            return None
        return standards.margin_rate(self.retail, landed)

    @property
    def margin_dollars(self) -> float | None:
        landed = self.landed_cogs
        if landed is None:
            return None
        return standards.margin_dollars(self.retail, landed)

    def to_row(self) -> dict:
        return {k: ("" if v is None else v) for k, v in asdict(self).items()}


def from_row(row: dict) -> Sku:
    """Build a Sku from an already header-mapped row."""
    return Sku(
        sku=str(row.get("sku", "")).strip(),
        vendor=str(row.get("vendor", "") or "").strip(),
        style_no=str(row.get("style_no", "") or "").strip(),
        category=str(row.get("category", "") or "").strip(),
        tier=str(row.get("tier", "") or "").strip() or None,
        retail=parse_money(row.get("retail")),
        cogs=parse_money(row.get("cogs")),
        freight=parse_money(row.get("freight")),
        cover_count=parse_int(row.get("cover_count")),
        frame=str(row.get("frame", "") or "").strip(),
        suspension=str(row.get("suspension", "") or "").strip(),
        foam=str(row.get("foam", "") or "").strip(),
        cover=str(row.get("cover", "") or "").strip(),
        notes=str(row.get("notes", "") or "").strip(),
    )


def load_csv(path: str) -> tuple[list[Sku], list[str]]:
    """Load a canonical SKU CSV.

    Returns (skus, errors). Rows that fail to parse are reported rather than
    dropped silently — a SKU that vanishes between intake and audit is worse
    than one that is loudly rejected.
    """
    skus: list[Sku] = []
    errors: list[str] = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        for lineno, raw in enumerate(reader, start=2):
            mapped = {}
            for key, value in raw.items():
                if key is None:
                    continue
                canonical = map_header(key)
                if canonical:
                    mapped[canonical] = value
            try:
                skus.append(from_row(mapped))
            except (ValueError, TypeError) as exc:
                label = mapped.get("sku") or f"row {lineno}"
                errors.append(f"{label}: {exc}")
    return skus, errors


def dump_csv(skus: Iterable[Sku]) -> str:
    """Serialize SKUs to canonical CSV text."""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(CANONICAL_COLUMNS))
    writer.writeheader()
    for sku in skus:
        writer.writerow(sku.to_row())
    return buf.getvalue()
