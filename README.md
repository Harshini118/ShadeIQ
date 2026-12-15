# ShadeIQ
### Global Beauty Market & Assortment Intelligence

A working Python business intelligence portfolio project investigating whether a larger shade assortment also has broader **digital lightness coverage**. Four Streamlit pages combine real swatches, competitor benchmarking and reviewable data-quality evidence. Built with AI coding assistance; see the development log for the division between generated work, automated verification and personal review still required.

## Why this project

Designed for a data science student interested in makeup, fashion and consumer behavior. The business problem is concrete: shade counts alone do not explain how sampled product assortments occupy the digital color spectrum. Hypothetical assortment managers, strategy analysts and global researchers need both descriptive metrics and clear limits before choosing what to investigate next. This project demonstrates requirements translation, multi-source cleaning, SQL reporting, lightweight app development and verification relevant to strategy/technology/globalization work; it does not claim an Apple client or business outcome.

## Functioning application

These are actual screenshots from the local Streamlit application, not mockups.

![Market overview](screenshots/market_overview.jpg)
![Shade spectrum](screenshots/shade_spectrum.jpg)

Additional captured views: [Competitive Intelligence](screenshots/competitive_intelligence.jpg), [Data Quality](screenshots/data_quality.jpg).

- **Market Overview:** six SQL-driven KPIs, brand rankings, bin distribution, calculated insights, 2018 sampled-market comparisons and source/retailer provenance.
- **Shade Spectrum Analytics:** actual source hex swatches with hover details, histogram, bin shares, selected product spectra and 2021 naming-category heatmap.
- **Competitive Intelligence:** selected brand/line comparisons, counts, endpoints, spans, balance, scatterplot, explicit sparse/absent-bin investigation flags and CSV report.
- **Data Quality & Methodology:** original/retained counts, missingness, repeated records, invalid colors, relationship integrity, reconciliation evidence, actual pytest evidence and definitions.

Dataset, brand, product, sampled market and inclusive HSL filters apply consistently. Reset clears filter state. Meaningful empty states handle zero matches. Comparison-panel choices are clearly separated from global filter scope. Swatch display sampling never changes aggregate calculations.

## Verified sources and coverage

| Primary source | Rows × columns | Brands | Product lines | Geographic scope |
|---|---:|---:|---:|---|
| The Pudding, May 2018 | 625 × 10 | 36 | 39 | Selected US, Nigeria, Japan, India assortments |
| The Pudding, January 2021 | 6,816 × 13 | 107 | 328 | US Sephora/Ulta complexion sample |

The 2018 sample comprises US 444, Nigeria 50, Japan 74 and India 57 observations. Market is derived from documented sampling groups; it is not brand nationality. The 2021 sample includes multiple complexion product types and out-of-stock products. It is not a complete national foundation inventory.

An auxiliary 2021 annotation CSV has **5,307 rows and 5,305 unique URL/image keys**. It adds naming categories to existing observations, not extra shades. Repeated annotation keys are aggregated before joining. All **7,441** primary observations are retained. Four ambiguous exact excess 2018 rows remain flagged; equal hex values alone never trigger deletion.

Attribution: [Beauty Brawl](https://pudding.cool/2018/06/makeup-shades/) by Jason Li and Amber Thomas with assistance from Divya Manian; [The Naked Truth](https://pudding.cool/2021/03/foundation-names/) by Ofunne Amaka and Amber Thomas. Original files: [makeup-shades](https://github.com/the-pudding/data/tree/master/makeup-shades), [foundation-names](https://github.com/the-pudding/data/tree/master/foundation-names). The upstream MIT notice is preserved in [data/raw/PUDDING_LICENSE](data/raw/PUDDING_LICENSE). Full collection methods, licenses and limitations: [DATA_SOURCES.md](DATA_SOURCES.md).

## Technology and architecture

**Python 3.12 · pandas · NumPy · SQL · DuckDB · Streamlit · Plotly · pytest · Git/GitHub**. Exact tested package versions are pinned in requirements.txt. No paid APIs, authentication, React, new retailer scraping or cloud infrastructure is needed locally.

```mermaid
flowchart LR
    A[Original CSVs and hashes] --> B[pandas profiling and cleaning]
    B --> C[DuckDB facts and dimensions]
    C --> D[Filtered SQL queries]
    D --> E[Streamlit and Plotly]
    E --> F[Descriptive insights and investigation]
    B --> G[Independent pandas checks]
    D --> G
    G --> H[Reconciliation and pytest evidence]
```

The pipeline verifies immutable source hashes, profiles before cleaning, standardizes compatible fields, retains original JSON and computes a common hex-derived HSL lightness. Source-specific facts are stacked using SQL UNION ALL. `observations` joins fact IDs to source, brand, product and market/retailer dimensions. The app loads that joined data, applies widgets to one DataFrame and registers it as a local in-memory `active` view for SQL aggregation. Every aggregate chart/table uses stored SQL; observation-level swatches and histograms use the filtered records.

Schema:

```text
sources 1 ── many brands 1 ── many products
   │                │                │
   ├── many markets │                │
   │          │     │                │
   └──────────┴─────┴── shade_observations (many)
```

Foreign keys connect facts to all four dimensions. Product keys are scoped to source/brand/market; brand keys are scoped to source. Combined totals of 143 brand IDs and 367 product IDs are not matched real-world entity counts. No forced cross-year join is performed. See [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## Six core KPIs

1. Total retained shade observations: COUNT(*).
2. Distinct source-scoped brands: COUNT(DISTINCT brand_id).
3. Distinct source-scoped product lines: COUNT(DISTINCT product_id).
4. Average observations per represented line: observations / lines.
5. Lightness category coverage: occupied valid bins / five × 100.
6. Distribution balance: `100 × [1 − Σ|bin share − 0.2| / 1.6]`.

Bins are [0,20), [20,40), [40,60), [60,80), [80,100]. Common HSL lightness is `100 × (max(R,G,B)+min(R,G,B))/2` with normalized RGB. Missing colors remain observations and are excluded from lightness denominators. No valid colors means undefined coverage/balance. Empty means undefined average. The uniform-bin reference is descriptive, not an ideal skin-tone population or an inclusivity score. Full purposes, denominators, filter behavior, SQL, examples and limitations: [KPI_DEFINITIONS.md](KPI_DEFINITIONS.md).

## Meaningful SQL

**12 analytical query files**, plus schema.sql, power the app: kpis, brand_rankings, shade_distribution, product_comparison, market_comparison, sparse_bins, narrow_products, naming_patterns, data_quality, source_summary, retailer_summary and brand_product_leaders.

Example from the project’s business logic:

```sql
SELECT source_id, brand, product_id, product, market,
       COUNT(*) AS shades,
       MAX(hsl_lightness)-MIN(hsl_lightness) AS span
FROM active
GROUP BY ALL
HAVING COUNT(hsl_lightness)>=5
ORDER BY span, brand;
```

This groups observations into lines, keeps lines with at least five valid swatches, and sorts the narrowest digital spans first. GROUP BY ALL is DuckDB shorthand for grouping the selected non-aggregate fields. Other queries use CTEs, CASE, INNER/LEFT/CROSS JOIN, UNION ALL and basic windows. [SQL_GUIDE.md](SQL_GUIDE.md) explains every analytical query line by line.

## Actual findings

- In the 2021 sample, **MAC Studio Fix Fluid SPF 15 Foundation has 63 observations** and an HSL span of **63.53 points**. **Morphe Fluidity Full-Coverage Foundation has 60** and a wider **72.55-point** span. More observations do not necessarily imply a larger endpoint span.
- **3,432 / 6,816 = 50.35%** of 2021 valid swatches lie in the 60–<80 HSL bin. This is a sample concentration, not a customer/demand share.
- The 2018 sample has **42 observations each** for Estée Lauder Double Wear and MAC Studio Fix. Fenty PRO FILT’R, Lancôme Teint Idole, Make Up For Ever Ultra HD and Maybelline Fit Me each have 40; their spans differ.
- Among 2018 lines with at least five valid swatches, IPSA Liquid Foundation has six observations and a **6.27-point** span. This supports swatch/current-assortment investigation, not an assertion about actual skin-tone suitability or demand.
- Pooled coverage is 100% in each dataset, while balance is **60.60 (2018)** and **56.43 (2021)**. Product-level spectra and distributions matter because pooled coverage can hide individual-line gaps. These unlike-sample differences are not historical market trends.

Recommended next steps: audit current assortments and swatch quality, inspect undertones/formulations and collect customer requirements before taking commercial action. No revenue, adoption, demand or time-saving impact is claimed. Supporting tables are in reports/.

## Verification actually executed

**57 automated pytest cases passed; zero failures/errors/skips. 4,696 reconciliation checks passed.** Evidence: [pytest output](reports/pytest_output.txt), [machine-readable test summary](reports/test_results.json), [JUnit XML](reports/pytest.xml), [reconciliation CSV](reports/reconciliation.csv), [summary](reports/reconciliation_summary.json), [profile](reports/DATA_PROFILE.md).

Hand-known tests cover valid/invalid hex, black/white/red lightness, exact bin boundaries, missing colors, repeated records, source IDs, fixture joins, KPI values, a separate brand/product denominator, percentages, empty scopes, missing denominators, filters and exports. Integration checks verify actual source counts and annotation cardinality. Streamlit AppTest exercises all four pages, default/source/single-brand/lightness filters, reset and empty states. A running browser was inspected and actual screenshots captured. The real comparison download button produced a three-line CSV covering 183 observations; counts, spans, coverage and balance were checked against the underlying rows. Simulated runtime tests are not a full accessibility or cross-browser audit.

Reconciliation compares SQL with a separate pandas path for six KPIs, bin counts/percentages, missingness/repeat members, product export counts/spans/coverage/balance and overlapping naming-category percentages. Raw-file and relationship audits check cardinality and identities. No observation exclusions, invalid hex, annotation orphans or mismatched foreign keys were found. The first test run found a real double-# validation bug; see AI_DEVELOPMENT_LOG.md for the correction and verification history.

## Local setup on this Mac

`uv` is already available on the development Mac. These commands create an isolated Python 3.12 environment in the project; they do not rely on the temporary development environment outside the deliverable.

```bash
cd "/Users/harshini_1/Documents/Codex/2026-12-03/files-pasted-by-the-user-you-2/outputs/ShadeIQ"
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -r requirements.txt
python -m src.pipeline
python -m src.verify
python -m streamlit run app.py
```

Open the local URL printed by Streamlit, normally [http://localhost:8501](http://localhost:8501). Stop with Control-C. Avoid rebuilding the database while serving the app; stop, rebuild, restart. If using an existing Python 3.12 installation instead of uv: `python3.12 -m venv .venv`, activate it, then `python -m pip install -r requirements.txt`.

The bundled raw files make normal rebuilds independent of network access. To re-download the **same pinned original snapshot**, run `python -m src.pipeline --download`. Do not change source commit/hash metadata without reviewing and updating source-specific tests and counts. The pipeline replaces only its generated database/output artifacts; raw originals remain available.

To query the database directly:

```python
import duckdb
with duckdb.connect('data/processed/shadeiq.duckdb', read_only=True) as con:
    print(con.execute('SELECT source_id, COUNT(*) FROM observations GROUP BY source_id').df())
```

For independent verification, calculate the five-shade fixture on paper, execute tests, inspect expected/actual reconciliation rows, compare source counts to raw CSVs, try empty and single-product filters, and recalculate one downloaded product report from the underlying observations. See PRACTICE_EXERCISES.md for the exact tasks.

## GitHub and optional Streamlit Community Cloud

The project is published publicly at [Harshini118/ShadeIQ](https://github.com/Harshini118/ShadeIQ) on the `main` branch. The repository includes the implementation, datasets and attribution, screenshots, tests, and [final project audit](FINAL_PROJECT_AUDIT.md). The audit records the project state before publication and retains its original findings and limitations. The ZIP archive is an earlier snapshot and omits Git metadata and this later audit.

The included [GitHub Actions workflow](https://github.com/Harshini118/ShadeIQ/actions) rebuilds and tests on pushes/PRs. Check its current run for remote validation results; the local 57-test and 4,696-check evidence above does not by itself establish a passing remote run.

After review and push, use Streamlit Community Cloud’s Create app flow, select the repository/branch and `app.py`, choose Python 3.12 in Advanced settings, then deploy. If ShadeIQ is nested inside another repository, the entrypoint is `ShadeIQ/app.py` and requirements.txt must remain beside it. Bundled raw/processed data and reports are included, so the app does not need a secret or runtime download. Official [deployment instructions](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) describe repository, entrypoint and Python-version settings. No cloud deployment or Linux/cloud compatibility result is claimed here; inspect remote build logs and rerun the checks there.

## Learn and explain the implementation

- [Stakeholder requirements and traceability](STAKEHOLDER_REQUIREMENTS.md)
- [Interview guide: fundamentals, 45 Q&A, walkthroughs and demo script](INTERVIEW_GUIDE.md)
- [45 hands-on exercises, active recall and a three-day schedule](PRACTICE_EXERCISES.md)
- [Separate answers and explanations](SOLUTIONS.md)
- [Final project audit](FINAL_PROJECT_AUDIT.md)
- [AI development and verification log](AI_DEVELOPMENT_LOG.md)
- [Resume claims supported by this implementation](RESUME_BULLETS.md)
- [Complete file inventory](FILE_INVENTORY.md)

Before putting the project on your résumé: independently recalculate KPIs, reproduce the annotation-cardinality issue, and build/test one UI modification before delivering the five-minute demo. The generated answers do not claim you personally performed those steps.

## Limitations and next improvements

Historical purposive samples; no matched longitudinal entities, representative population, current inventory, sales, demand or profitability. HSL is a digital proxy with arbitrary bins; it cannot validate skin tone, undertone or wear performance. 2018 repeated observations remain ambiguous. Naming categories are subjective and overlapping. Source-scoped case normalization is conservative; future identity problems need reviewed crosswalks. Full records are loaded into memory, appropriate for this small MVP. Documentation and browser snapshots are build-time artifacts and should be refreshed after edits.

Next improvements: labeled bin/deduplication sensitivity analysis; current comparable licensed data; reviewed within-source identity crosswalks where justified; broader accessibility/browser review; stakeholder feedback; and direct BI-tool work if you want to demonstrate Tableau/Power BI separately. No advanced ML is needed for this decision problem.
