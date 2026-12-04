# Six core assortment KPIs

All six use the **same filtered `active` SQL view**. Dataset, brand, market, product, inclusive HSL slider and unavailable-swatch checkbox apply before aggregation. Empty brand/product/market selections mean all available options; empty dataset selection returns no data. Invalid dependent choices are removed when parent filters change. Source-specific analyses are the default (2021). Combined counts describe pooled source-scoped observations only.

Let N = retained filtered observation rows; B = distinct brand IDs; P = distinct product IDs; V = valid lightness observations; nᵢ = valid observations in bin i; pᵢ = nᵢ/V; K = 5. SQL: [kpis.sql](sql/kpis.sql). Input: either/both source observations, with one row per retained source row. The annotation join never adds observation rows.

| KPI | Business purpose and exact definition | SQL calculation | Missing/zero handling | Interpretation and limitations |
|---|---|---|---|---|
| Shade observations | Size of the selected sample; N | `COUNT(*)` | Includes retained missing swatches and ambiguous repeats; empty = 0 | Observations, not verified unique shades or current inventory |
| Distinct brands | Breadth of sampled brands; B | `COUNT(DISTINCT brand_id)` | Source-scoped generated IDs; no missing brand names in actual files; empty = 0 | Cross-year identities are not matched |
| Distinct product lines | Breadth of sampled lines; P | `COUNT(DISTINCT product_id)` | Product IDs include source, brand and market; empty = 0 | Filtered represented lines, not a master product catalog |
| Average shades / line | Typical represented assortment size; N/P | `observations*1.0/NULLIF(products,0)` | All rows in N; empty P returns NULL/“—” | Unweighted mean across represented lines; lightness filters reduce line counts and rows |
| Lightness category coverage | Coarse digital breadth; 100 × count(nᵢ>0)/5 | `100.0*COUNT(nonempty_bins)/5` | Valid swatches only; V=0 returns NULL | At most five categories; pooled 100% can hide gaps in individual lines; sensitive to chosen boundaries |
| Distribution balance | Descriptive evenness reference; `100 × [1 − Σ|pᵢ−0.2|/1.6]` | `100*(1-SUM(ABS(n/valid-0.2))/1.6)` | Include zero-count bins; V=0 returns NULL | 100 = equal shares; 0 = all valid swatches in one bin. Not a proprietary inclusivity score or a claim about ideal demand |

The 1.6 denominator is the maximum L1 distance from a uniform five-bin distribution: `|1−0.2| + 4×|0−0.2| = 1.6`. A two-bin distribution with shares 0.5,0.5,0,0,0 has distance 1.2 and balance 25. A five-shade fixture with one observation in each bin has balance 100.

Lightness bins: **0–<20; 20–<40; 40–<60; 60–<80; 80–100**. Upper slider bounds are inclusive; bin upper boundaries are exclusive except 100. All colors are recomputed with HSL, described in DATA_SOURCES.md. These are digital appearance categories, not validated skin-tone classifications.

Other displayed metrics are supporting diagnostics, not additional core KPIs: span = max−min HSL; category share = bin count / valid swatches; sparse = <10% within a product, absent = 0. At least five valid swatches are required for the narrow-line list. Comparison selections affect the comparison panels/export; the scatterplot always shows the global filtered population. Every relevant scope is labeled.

Source-specific baseline values:

| Sample | N | B | P | N/P | Coverage | Balance |
|---|---:|---:|---:|---:|---:|---:|
| 2018 | 625 | 36 | 39 | 16.0256 | 100% | 60.6000 |
| 2021 | 6,816 | 107 | 328 | 20.7805 | 100% | 56.4334 |

These differences describe different samples; they are not temporal growth or market change.
