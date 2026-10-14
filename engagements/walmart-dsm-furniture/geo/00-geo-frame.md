# Geographic frame: DSM-FURN

Seed version. Session 1 validates the cell boundaries against ACS ZCTA data and drive-time
results. Do not report on a cell until its row in `cells.csv` is marked `validated`.

## Boundaries

| Use | Boundary | Notes |
|---|---|---|
| Reporting (administrative) | Des Moines–West Des Moines MSA counties: Polk, Dallas, Warren, Madison, Jasper, Guthrie `[CONFIRM current OMB delineation]` | Use for ACS, QCEW and Iowa DOR county tables |
| Behavior (commercial): region `R` | ~90-min showroom-pull area: MSA plus Story, Marion, Boone, Marshall | Where destination furniture showrooms draw from. Its edges are contested by Ames (Furniture Mart USA, Nov 2025), and from 2028 by Homemakers' own Tiffin store in eastern Iowa. |
| Behavior: sector | West, North, East, South, Core (see `cells.csv`) | Where households form vs where retail capacity sits |
| Behavior: cell | ZIP clusters within a sector | Drive time to an assortment, delivery cost per stop |
| Behavior: corridor | Named retail corridors | Where stores cluster. Cells are where customers live. |

## Corridors (seed, store inventory pending)

| Code | Corridor | Sector | Why it matters (Hypothesis) |
|---|---|---|---|
| K-DOUG | Douglas Ave / I-35/80, Urbandale | West/Core edge | Homemakers flagship (R-003). This is the metro's furniture destination. |
| K-HICK | Hickman Rd, Clive–Waukee | West | NFM Clive (non-furniture, R-004), At Home Clive (R-007), growth frontier |
| K-JORD | Jordan Creek Pkwy / Mills Civic, WDM | West | Slumberland WDM (R-008), specialty home |
| K-MERL | Merle Hay Rd | Core/North | Older retail node: test re-tenanting of vacant boxes |
| K-ANKY | Ankeny I-35 / SE Delaware–SE 16th | North | Slumberland Ankeny (R-008), fastest raw growth (R-010) |
| K-ARMY | E Army Post Rd / SE 14th | South | Slumberland DSM (R-008). Value-tier corridor for the south side. |
| K-ALTO | Altoona / 8th St SW / I-80 | East | East growth node |

## Competing magnets outside R (each reduces Des Moines showroom pull)

- Ames: Furniture Mart USA, 91,000 sq ft, opened Nov 2025 (R-005).
- Tiffin (eastern Iowa): Homemakers, 200,000 sq ft, opening 2028 (R-003). Same owner, so it is a cannibalization question for Homemakers, not just a competitive one.
- Omaha NFM flagship, Kansas City and Twin Cities IKEA: `[CONFIRM drive times]`. These matter for premium and destination trips, not for value-tier shoppers.
