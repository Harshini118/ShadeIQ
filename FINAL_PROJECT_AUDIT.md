# FINAL PROJECT AUDIT — ShadeIQ

**Report date:** December 15, 2026, America/Los_Angeles.  
**Audited implementation:** local Git commit `2a73a406322de82d2046732018b89d64a1e9ff9d`.  
**Result:** functional, locally tested portfolio MVP; six KPIs, 12 analytical SQL queries, 57 passing pytest cases and 4,696 passing reconciliation checks. One comparison-reset limitation was reproduced. No Tableau integration or public GitHub publication is verified.

The implementation was not changed during this audit. The pipeline and test runner regenerated their existing data/report artifacts; this audit document is new. Source code, SQL, tests, requirements, app configuration and CI configuration have no differences from the audited commit. The existing ZIP archive and FILE_INVENTORY.md were not refreshed; this report describes the project directory, including this new report.

## 1. Project overview and business objective

**ShadeIQ — Global Beauty Market & Assortment Intelligence** investigates whether larger sampled complexion assortments necessarily have broader digital shade coverage. It helps hypothetical retailer assortment managers, product strategy analysts and global market researchers compare product counts, digital lightness distributions, naming annotations and potential areas for further investigation.

Its business purpose is to support an evidence-based shortlist for current assortment and customer research. It does not measure sales, customer demand, revenue, profitability or market opportunity. The connection to strategy, technology and globalization is requirements translation, multi-source analysis, market-context preservation, a lightweight reporting application and verification of AI-assisted work. No Apple engagement or real client is claimed.

## 2. Actual technologies used

| Technology | Verified version/status | Actual role |
|---|---|---|
| Python | 3.12.13 | Pipeline, application, validation and tests |
| pandas | 3.1.2 | CSV loading, cleaning, filtering, joins and independent reconciliation |
| NumPy | 2.5.5 | Evenly spaced swatch-display sampling |
| DuckDB | 2.0.1 | Local relational database and SQL aggregation of filtered DataFrames |
| SQL | 12 analytical files plus schema.sql | Dashboard aggregations, distributions, comparisons and quality summaries |
| Streamlit | 1.68.0 | Four-page application, widgets, state, tables and downloads |
| Plotly | 7.2.0 | Interactive charts, real-color swatches and tooltips |
| pytest | 9.2.0 | 57 executed test cases, including Streamlit AppTest |
| Git | 2.56.0 | Local repository and initial implementation commit |
| GitHub Actions | Workflow file exists | Configured rebuild/test workflow; remote execution not verified |
| HTML/CSS | Embedded styling | Cream/rose/taupe palette, typography and KPI cards |
| uv | Used for local environment/dependencies | Python environment setup; not an application dependency |

GitHub hosting/publication is not complete: `git remote -v` returned no remotes. Black was used during development for formatting, not as an app dependency. The bundled R script is upstream provenance and is not executed by ShadeIQ. Upstream Playwright/R collection methods are not a scraping feature of this implementation. There is no custom React frontend, ML model, paid API, authentication, Tableau or Power BI integration. Dashboard insight text is calculated/template-based; no live AI API generates it.

## 3. Complete repository file structure

There are **85 project files** in this snapshot: 84 existing tracked files plus this audit. Git internals, Python/pytest caches and the temporary development environment outside the project are omitted. The sibling ShadeIQ.zip is an earlier package, not part of this repository tree.

```text
ShadeIQ/
├── .github/
│   └── workflows/
│       └── validation.yml
├── .streamlit/
│   └── config.toml
├── data/
│   ├── processed/
│   │   ├── shade_observations.csv
│   │   └── shadeiq.duckdb
│   └── raw/
│       ├── 2018_README.md
│       ├── 2018_shades.csv
│       ├── 2021_README.md
│       ├── allCategories.csv
│       ├── allShades.csv
│       ├── allShades.R
│       ├── manifest.json
│       └── PUDDING_LICENSE
├── pages/
│   ├── __init__.py
│   ├── competitive_intelligence.py
│   ├── data_quality.py
│   ├── market_overview.py
│   └── shade_analytics.py
├── reports/
│   ├── brand_rankings.csv
│   ├── browser_comparison.csv
│   ├── browser_export_verification.json
│   ├── data_profile.json
│   ├── DATA_PROFILE.md
│   ├── environment.json
│   ├── market_comparison.csv
│   ├── naming_patterns.csv
│   ├── narrow_products.csv
│   ├── product_comparison.csv
│   ├── pytest.xml
│   ├── pytest_output.txt
│   ├── reconciliation.csv
│   ├── reconciliation_summary.json
│   ├── retailer_summary.csv
│   ├── source_summary.csv
│   ├── test_results.json
│   └── VERIFICATION.md
├── screenshots/
│   ├── competitive_intelligence.jpg
│   ├── data_quality.jpg
│   ├── market_overview.jpg
│   └── shade_spectrum.jpg
├── sql/
│   ├── brand_product_leaders.sql
│   ├── brand_rankings.sql
│   ├── data_quality.sql
│   ├── kpis.sql
│   ├── market_comparison.sql
│   ├── naming_patterns.sql
│   ├── narrow_products.sql
│   ├── product_comparison.sql
│   ├── retailer_summary.sql
│   ├── schema.sql
│   ├── shade_distribution.sql
│   ├── source_summary.sql
│   └── sparse_bins.sql
├── src/
│   ├── __init__.py
│   ├── clean_data.py
│   ├── config.py
│   ├── database.py
│   ├── download_data.py
│   ├── metrics.py
│   ├── pipeline.py
│   ├── validation.py
│   ├── verify.py
│   └── visualization.py
├── tests/
│   ├── conftest.py
│   ├── test_app.py
│   ├── test_cleaning.py
│   ├── test_metrics.py
│   └── test_validation.py
├── .gitignore
├── AI_DEVELOPMENT_LOG.md
├── app.py
├── DATA_DICTIONARY.md
├── DATA_SOURCES.md
├── FILE_INVENTORY.md
├── FINAL_PROJECT_AUDIT.md
├── INTERVIEW_GUIDE.md
├── KPI_DEFINITIONS.md
├── PRACTICE_EXERCISES.md
├── pytest.ini
├── README.md
├── requirements.txt
├── RESUME_BULLETS.md
├── SOLUTIONS.md
├── SQL_GUIDE.md
├── STAKEHOLDER_REQUIREMENTS.md
└── THIRD_PARTY_NOTICES.md
```

## 4. Dataset sources, counts and geography

The original bytes are pinned to The Pudding data repository commit `381c59b1f076e68d29c79542e5b3658713f63828`. All seven downloaded source/provenance files matched the SHA-256 values in data/raw/manifest.json during the rebuild. No retailer scraping or fresh source download was needed for this audit.

| File | Original dimensions | Retained/processed observations | Brands | Brand/product pairs | Geographic scope |
|---|---:|---:|---:|---:|---|
| 2018_shades.csv | 625 × 10 | 625 | 36 | 39 | Selected US, Nigeria, Japan and India assortments |
| allShades.csv, 2021 | 6,816 × 13 | 6,816 | 107 | 328 | US Sephora/Ulta complexion products |
| allCategories.csv, auxiliary | 5,307 × 9 | 5,305 unique annotation keys; not extra shade observations | 93 | 270 | Annotation subset of the US 2021 sample |

**Combined retained primary observations: 7,441. Excluded primary observations: 0.** The common schema has 143 source-scoped brand IDs and 367 source-scoped product IDs. These are not counts of matched unique real-world brands/products across years. The market dimension has six source/market/retailer contexts, not six countries.

**2018 source and methods.** [Original dataset and README](https://github.com/the-pudding/data/tree/master/makeup-shades); [Beauty Brawl article](https://pudding.cool/2018/06/makeup-shades/). Story/illustrations: Jason Li; code: Amber Thomas; assistance: Divya Manian. Collection: May 2018. The publishers selected bestseller/recommended brands and sampled liquid foundation lines, recording website swatches and Photoshop Lab lightness. There are no shade names or shade IDs in this file. Groups 0–4 are mapped to the article's US-context samples; 5, 6 and 7 map to Nigeria, Japan and India. This derived sampling context is not brand nationality.

| 2018 sampled market | Observations | Brands within market | Product lines |
|---|---:|---:|---:|
| United States | 444 | 16 | 16 |
| Japan | 74 | 8 | 8 |
| India | 57 | 9 | 9 |
| Nigeria | 50 | 5 | 6 |

Some brands occur in multiple markets, so within-market brand counts must not be summed into a unique-brand count.

**2021 source and methods.** [Original dataset and README](https://github.com/the-pudding/data/tree/master/foundation-names); [The Naked Truth article](https://pudding.cool/2021/03/foundation-names/). Story: Ofunne Amaka; data/code: Amber Thomas. Collection: Sephora US on January 11, 2021, and Ulta US on January 18, 2021. The publishers collected descriptions/swatches, extracted names/colors, removed untinted/transparent shades and consolidated overlapping retailer products. The sample includes out-of-stock products and multiple complexion types, including powders and tinted moisturizers. It is not exclusively liquid foundation. Retained provenance: 2,813 Sephora observations/146 lines and 4,003 Ulta observations/182 lines, after publisher consolidation.

The repository's MIT notice is preserved in data/raw/PUDDING_LICENSE and attribution is documented. The two observation samples differ in period, product scope, selection rules and geography; their differences are not verified historical growth or national market estimates.

## 5. Exact cleaning and transformation steps

1. Verify every pinned raw/provenance file against its manifest hash. Profile original rows, columns, inferred types, brands/products, missingness and exact repeats before cleaning.
2. Read raw CSV columns as pandas strings, preserving numeric-looking shade labels. Empty strings and literal `NA` are treated as missing; raw files remain unchanged.
3. Convert working column names to lowercase snake case. Collapse text whitespace. Brand/product key inputs are casefolded within each source; display spelling is retained. No fuzzy cross-year matching or undocumented alias crosswalk is used.
4. Accept exactly six hexadecimal digits with at most one optional leading `#`; trim outside whitespace and normalize valid values to uppercase `#RRGGBB`. Invalid/missing colors become NULL without deleting observations. Actual invalid/missing primary hex count is zero.
5. Recompute both datasets' lightness as `100 × (max(R,G,B)+min(R,G,B))/2`, with RGB channels divided by 255. Preserve original lightness and its source model separately. The 2018 Lab column ranges 11–95 despite the README's 0–1 description; it is not mixed with HSL.
6. Assign bins `[0,20)`, `[20,40)`, `[40,60)`, `[60,80)`, `[80,100]`; unavailable lightness gets no bin. These are arbitrary transparent digital categories, not validated skin-tone categories.
7. Derive market/retailer/date provenance. Keep 2018 date at month precision. Infer 2021 retailer from product URL and attach the documented retailer collection day.
8. Create deterministic IDs from JSON-serialized inputs using 24 hexadecimal SHA-256 characters: observation = source/data-row number; brand = source/normalized brand; product = source/brand/normalized product/market; market context = source/market/retailer. Source row numbers are generated references, not publisher shade IDs.
9. Keep original 2021 word names and specific labels as nullable fields. UI labels fall back to specific/name, description or an explicitly unnamed source-row reference. All original source columns are retained in original_json; raw CSVs preserve original bytes.
10. Flag all members of exact raw-row repeats. Flag candidate repeats on source/product/label/hex/URL/image. **Delete no primary observations**, including distinct shades sharing a hex. The four excess exact 2018 rows have eight flagged members. Generated 2018 row labels are unique, so the candidate-label flag is not a substitute for the exact-repeat flag.
11. Aggregate auxiliary category sets by URL/image before a validated one-to-one left join. Two repeated annotation keys reduce 5,307 annotation rows to 5,305 unique keys; all match. Do not overwrite allShades word names with annotation names or append annotations as new observations.
12. Concatenate compatible cleaned frames, write the processed CSV, populate source/brand/product/market dimensions and insert facts with SQL UNION ALL. Join dimensions through legitimate IDs; no cross-year product identity join is forced.

Missingness retained: 2018 has 12 missing values each in source H/S/V; shade name and specific label are unavailable for all 625 rows. In 2021, 1,861 word names and 1,911 specific labels are missing. Valid common lightness exists on all 7,441 retained observations.

An independent NumPy recomputation directly from both raw hex columns agreed with all 7,441 cleaned lightness values; maximum absolute floating-point difference was approximately `1.42e-14`. The provided 2021 HSL values, scaled by 100, differed from recomputed values by at most approximately `5.68e-14`.

## 6. Implemented SQL and purpose

All 12 analytical files were executed on the nonempty combined data during this audit. The automated suite also executes all 12 on an empty typed DataFrame. They operate on the app's filtered `active` view, not merely static résumé examples.

| SQL file | Purpose | Combined output rows |
|---|---|---:|
| kpis.sql | Six shared-scope KPI calculations with protected denominators | 1 |
| brand_rankings.sql | Source-specific brand observation counts, line counts and averages | 143 |
| shade_distribution.sql | Five-bin counts and valid-swatch percentages, including zero bins | 5 |
| product_comparison.sql | Product counts, endpoints, span, bin coverage and balance; powers comparison export | 367 |
| market_comparison.sql | 2018 sampled-market counts, means and endpoints | 4 |
| sparse_bins.sql | Product/bin counts and explicit absent or <10% investigation flags | 1,835 |
| narrow_products.sql | Narrowest spans among lines with at least five valid swatches | 328 |
| naming_patterns.sql | Distinct overlapping naming-category memberships and within-bin percentages | 69 |
| data_quality.sql | Filtered missing fields and flagged-repeat member counts | 2 |
| source_summary.sql | Source/year observation, identity, market and valid-color counts | 2 |
| retailer_summary.sql | Retained retailer/date provenance summaries | 3 |
| brand_product_leaders.sql | DENSE_RANK of line sizes within each source/brand | 367 |

schema.sql creates five tables with primary/foreign keys and the joined observations view. The loader uses UNION ALL for compatible source facts. The implementation uses SELECT, WHERE, DISTINCT, ORDER BY, GROUP BY, HAVING, COUNT, SUM, AVG, MIN/MAX, CASE, INNER/LEFT/CROSS JOIN, CTEs and basic windows. GROUP BY ALL is a DuckDB-specific shorthand. SQL_GUIDE.md provides query walkthroughs.

## 7. Implemented dashboard features and KPI definitions

**Global controls:** dataset, source-scoped brand, product line, sampled market, inclusive HSL bounds, inclusion of unavailable swatches, global reset and filtered-observation CSV download. Empty dataset selection produces an empty state; empty brand/product/market selections mean all available. Dependent sidebar selections are pruned when their options change. Multiple sources trigger a comparability warning. The default sample is 2021.

| Page | Implemented features |
|---|---|
| Market Overview | Six KPI cards, source/year context, five-bin distribution, top-ten sampled brand counts, calculated narrative finding, investigation text, 2018 market table/mean chart, source and retailer summaries |
| Shade Spectrum Analytics | Actual-hex swatch grid, hover metadata, histogram, bin shares, up to eight selected product spectra, 2021 naming-category heatmap |
| Competitive Intelligence | Optional comparison-brand selection, up to eight selected product lines, global count-versus-span scatterplot, selected count/span bars, comparison table/CSV, sparse/absent-bin table, narrow-line list, within-brand leaders |
| Data Quality & Methodology | Full-build profile/reconciliation/test evidence, current-filter quality table, original source counts, duplicate/missingness/relationship details, reconciliation CSV download and methodology/definition expanders |

The grid displays 120, 240, 480 or 960 evenly spaced observations from the sorted valid spectrum; it is not necessarily every filtered observation. Metrics still use all filtered rows. Competitive brand choices narrow candidate product lines; numerical comparison panels are at product-line level. The scatterplot uses the global filtered population, while comparison table/bars/export use the selected lines. Quality build artifacts describe the full build and are labeled separately from the filtered quality table.

Let N = retained filtered observations, B = distinct source-scoped brand IDs, P = distinct represented product IDs, V = valid swatches, n_i = valid observations in bin i, and p_i = n_i/V.

| Core KPI | Business purpose | Exact definition / SQL basis |
|---|---|---|
| Shade observations | Selected sample size | N = COUNT(*) |
| Distinct brands | Breadth of represented sampled brands | B = COUNT(DISTINCT brand_id) |
| Distinct product lines | Breadth of represented lines | P = COUNT(DISTINCT product_id) |
| Average shades per line | Assortment size per represented line | N/P; `observations*1.0/NULLIF(products,0)` |
| Lightness category coverage | Coarse digital breadth | `100 × count(n_i>0)/5` |
| Distribution balance | Distance from an explicit even-bin reference | `100 × [1 − SUM(ABS(p_i−0.2))/1.6]` |

N includes retained observations with missing colors; lightness measures use only V. Empty counts are zero, P=0 gives undefined average, and V=0 gives undefined coverage/balance. Undefined cards use a dash when rendered; empty result pages display a message. Global filters precede all KPI SQL, so lightness filters can change N/P and create apparent coverage gaps.

The balance denominator 1.6 is the maximum five-bin L1 distance from uniform shares: `0.8 + 4×0.2`. Equal shares give 100; a single occupied bin gives 0. Neither balance nor equal-width HSL coverage is a complete measure of inclusivity or an ideal customer distribution. HSL describes digital RGB appearance, not actual skin tone, undertone, luminance, wear performance or clinical categories.

## 8. Actual numerical findings

| Source | N | B | P | Average shades/line | Coverage | Balance |
|---|---:|---:|---:|---:|---:|---:|
| 2018 | 625 | 36 | 39 | 16.025641 | 100% | 60.600000 |
| 2021 | 6,816 | 107 | 328 | 20.780488 | 100% | 56.433392 |

| HSL bin | 2018 observations | 2018 share | 2021 observations | 2021 share |
|---|---:|---:|---:|---:|
| 0–<20 | 7 | 1.12% | 11 | 0.1614% |
| 20–<40 | 90 | 14.40% | 714 | 10.4754% |
| 40–<60 | 156 | 24.96% | 1,670 | 24.5012% |
| 60–<80 | 291 | 46.56% | 3,432 | 50.3521% |
| 80–100 | 81 | 12.96% | 989 | 14.5100% |

**Count versus breadth, 2021:**

| Product line | Observations | HSL span | Category coverage | Balance |
|---|---:|---:|---:|---:|
| MAC Studio Fix Fluid SPF 15 Foundation | 63 | 63.5294 | 80% | 46.8254 |
| Morphe Fluidity Full-Coverage Foundation | 60 | 72.5490 | 100% | 62.5000 |
| SEPHORA COLLECTION 10 Hour Wear Perfection Foundation | 60 | 55.6863 | 80% | 37.5000 |

MAC has more observed shades than Morphe in this sample, but a narrower endpoint span. The two 60-observation lines also have different spans. This is a descriptive counterexample to assuming count alone determines digital breadth, not evidence of causality or unmet demand.

Other verified findings:

- bareMinerals has 370 observations across 15 sampled 2021 lines; Tarte 242 across 12; Clinique 232 across 16. These are multi-line totals, not single-product ranges.
- In 2018, Maybelline totals 54 observations across two sampled lines. Estée Lauder Double Wear and MAC Studio Fix each have 42 observations; their spans are 63.5294 and 55.8824.
- IPSA Liquid Foundation, Japan 2018, has six observations and a 6.2745-point span. Clinique Almost Powder Makeup, US 2021, has six and a 0.5882-point span. Product type and swatch quality must be reviewed before interpreting narrowness.
- 2018 sampled mean HSL: US 59.8582; Japan 71.7329; India 69.8005; Nigeria 48.8431. Independent pandas means agreed with SQL for all four markets. These are unequal purposive sample summaries, not national skin-tone distributions or preferences.

A defensible recommendation is to audit current assortment, swatch accuracy, undertones, wear performance and customer requirements before acting. Pooled 100% coverage can conceal gaps in individual product lines. No sales, demand, demographic or commercial-impact conclusions are supported.

## 9. Reconciliation methodology and results

The pipeline compares SQL against a separate pandas implementation, direct group calculations and independent naming-membership counting. It checks six KPIs; bin counts/percentage denominators; missingness/repeat flags; exported product counts/spans/coverage/balance; naming counts/percentages; raw-to-clean identities; unique IDs; and relationship/cardinality integrity. Floating comparisons use relative tolerance 1e-10 and absolute tolerance 1e-9, with paired undefined values treated as equivalent.

| Scope | Checks | Passed | Failed |
|---|---:|---:|---:|
| Combined | 1,634 | 1,634 | 0 |
| 2018 | 179 | 179 | 0 |
| 2021 | 1,473 | 1,473 | 0 |
| Lightness 40–60, inclusive | 1,320 | 1,320 | 0 |
| Single brand | 31 | 31 | 0 |
| Single product | 27 | 27 | 0 |
| Empty | 18 | 18 | 0 |
| Pipeline/raw/relationship audits | 14 | 14 | 0 |
| **Total** | **4,696** | **4,696** | **0** |

Relationship results: 7,441 input facts → 7,441 joined rows; 7,441 unique observation IDs; zero orphan or mismatched relationships. Annotation results: 5,305 unique matched swatches, zero unmatched annotation rows and 6,816 retained 2021 observations after joining. This audit independently reproduced the unsafe unaggregated annotation join: it produces **6,818 rows**, confirming why key aggregation is necessary.

The pipeline rerun returned exactly:

```text
{
  "rows": 7441,
  "reconciliation_checks": 4696,
  "failed": 0
}
```

Evidence: reports/reconciliation.csv, reconciliation_summary.json, data_profile.json and the regenerated analytical CSVs. Passing reconciliation is agreement under documented definitions, not proof of representative sampling or real-world inclusivity.

## 10. Automated tests and actual output

Reran `python -m src.verify`, which invokes `python -m pytest -q --junitxml=reports/pytest.xml`. Final recorded execution: **2026-12-15T10:29:30.797018+00:00**. Exit code 0.

```text
.........................................................                [100%]
57 passed in 4.59s
```

| Test module | Executed cases |
|---|---:|
| tests/test_cleaning.py | 31 |
| tests/test_metrics.py | 16 |
| tests/test_validation.py | 6 |
| tests/test_app.py | 4 |
| **Total** | **57** |

**Failed: 0. Errors: 0. Skipped: 0.** Counts include parameterized cases. The fixtures include five manually known shades across two brands/two products, plus an independently varied three-product case. Coverage includes hex validation, HSL examples/boundaries, missing data, repeat retention, IDs, joins, KPIs, denominator/percentage handling, filtered/empty scopes, exports, naming heatmap undefined cells and real source counts.

The existing AppTest cases exercise all four pages, default values, source switching, empty/reset behavior, a single brand and no-match lightness filtering. They do not exhaust every browser/control combination. The extra comparison-reset audit probe found a limitation outside these assertions; it is not represented as a failing pytest case. Evidence: reports/pytest_output.txt, pytest.xml and test_results.json.

## 11. Application launch and testing status

**Successfully launched again during this audit** using Streamlit on 127.0.0.1:8501. A fresh contained server process returned:

```text
LIVE_SERVER_HEALTH {"status": 200, "body": "ok"}
```

The process was stopped after the check. A preliminary probe encountered a connection refusal after the earlier background session was unavailable; a fresh launch resolved it. This is not evidence of a calculation failure.

All four pages were also rerun through Streamlit AppTest with no unhandled exceptions. Prior development included actual browser inspection, real screenshots and a comparison-button download: three selected lines covering 183 observations. Existing browser export evidence was inspected; no new visual browser session/download was performed in this audit. Current export calculations were rerun through reconciliation and tests. Stored screenshots are prior captures, not new audit screenshots. No public deployment, remote CI success, Tableau execution or full accessibility/cross-browser audit is verified.

## 12. Incomplete work, known behavior, assumptions and limitations

- **Reproduced reset limitation:** selecting MAC in the comparison-brand widget and clicking Reset filters leaves MAC selected. The reset clears global sidebar keys but page-specific comparison widgets have implicit keys; the listed compare_brands/compare_products reset keys are not assigned to them. No exception occurred. This was documented, not changed.
- The 57 tests pass but do not assert complete reset of comparison-panel state. Passing tests must not be described as an exhaustive guarantee that all controls reset.
- Original sampling is historical, unequal and purposive. 2021 contains different complexion types. Source differences cannot establish temporal trends, current stock, market size or population demand.
- Four ambiguous excess 2018 rows remain retained. Counts are observations, not verified unique shade identities. Source names/IDs are unavailable in 2018.
- HSL bins, uniform balance and the <10% sparse threshold are descriptive choices. Endpoint span is sensitive to extremes; pooled coverage can mask individual gaps. Current lightness filters can create apparent absences.
- Naming categories are subjective, overlapping publisher annotations. Within-bin percentages use annotated valid swatches and can sum above 100% across categories. Additional annotation names do not overwrite missing source names.
- IDs use source-scoped text and data-row order, not reliable cross-year entity matches. Future missing identities, changed row order, unexpected groups or new sources need review; the current pipeline supports the two known schemas.
- Global data/report captions contain snapshot-specific counts and duplicate statements. Rebuilding with different data would require documentation/UI-caption review; pinned-source tests intentionally expect the existing counts.
- Current verification uses the existing Python 3.12 environment; no fresh dependency installation, Linux/cloud execution, remote GitHub Actions run or comprehensive performance/accessibility test was performed in this audit.
- The Git repository has no remote; public publication and Streamlit Cloud deployment remain unverified. Generic CSV exports exist, but no Tableau artifact/integration does.
- The earlier ZIP, FILE_INVENTORY.md, README verification timing and reports/VERIFICATION.md are historical build artifacts. Use this audit and regenerated pytest/reconciliation artifacts for the current audit status. The archive was not updated to include this report.

Earlier development defects documented as fixed include accepting ##FFFFFF, truncated overview cards and showing undefined naming denominators as zero. The double-# and naming-denominator regression cases pass now. No new implementation fix or feature was added during this audit.

## 13. Tableau status

**No functional Tableau integration exists.** There are no .twb, .twbx or .hyper artifacts, no Tableau connector/API implementation and no verified Tableau import, workbook, dashboard or publication. The application and pipeline generate ordinary CSVs that could be imported into Tableau, but **Tableau readiness has not itself been tested**. Claim Streamlit/Plotly dashboard development and CSV exports; do not claim Tableau or Power BI experience from this implementation.

## 14. Exact Mac commands

The following starts from the actual project directory. uv is already available on this Mac. Create the project environment once; activate it in later terminals.

```bash
cd "/Users/harshini_1/Documents/Codex/2026-12-03/files-pasted-by-the-user-you-2/outputs/ShadeIQ"
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -r requirements.txt
python -m src.pipeline
python -m src.verify
python -m streamlit run app.py
```

Open the local URL printed by Streamlit, normally http://localhost:8501. Stop with Control-C before rebuilding the database. The audit itself used the existing interpreter at `../../work/.venv/bin/python`, not a new installation. The commands above are the supplied reproducible setup procedure; a fresh environment installation was not repeated in this audit.

For later launches:

```bash
cd "/Users/harshini_1/Documents/Codex/2026-12-03/files-pasted-by-the-user-you-2/outputs/ShadeIQ"
source .venv/bin/activate
python -m streamlit run app.py
```

For verification only, stop the app and run `python -m src.pipeline` followed by `python -m src.verify`. To re-download the same pinned raw snapshot, use `python -m src.pipeline --download`; this network-download step was not repeated in this audit. Do not use `python -O` for verification because some pipeline safeguards use assertions.

## 15. Two supported Google XYZ-style resume bullets

Use after independently reviewing the implementation and being able to explain your contribution. These quantify project scope and verification, not invented business impact.

- Evaluated assortment size versus digital breadth across 7,441 published observations by standardizing a 625-row, four-market foundation sample and a separate 6,816-row US complexion sample with pandas and DuckDB SQL.
- Built an AI-assisted, four-page Streamlit benchmarking app covering six KPIs, validated through 57 passing pytest cases and 4,696 reconciliation checks using Python, 12 analytical SQL queries and Plotly.

Suggested stack: Python, SQL, DuckDB, pandas, Streamlit, Plotly, AI-Assisted Development. Do not add Tableau, live deployment, commercial impact or claims that all observations came from four countries.

## 16. AI assistance and personal review still required

| Area | Implemented/verified through AI-assisted work | What you still need to do personally |
|---|---|---|
| Requirements | Hypothetical stakeholders, questions, traceability | Explain the decisions and personalize motivation truthfully |
| Data | Source investigation, download/hash handling, profiling/cleaning | Inspect raw rows, explain dates/sampling, duplicate retention and missingness |
| SQL/database | Schema, IDs, joins, UNION ALL and 12 analytical files | Trace joins/CTEs/windows and independently recalculate a real product |
| Metrics | Six definitions, HSL/bins and balance implementation | Derive HSL and the 1.6 denominator on paper; explain limitations |
| App | Four pages, widgets, charts, exports and styling | Demonstrate scope changes, verify an export and understand the reset limitation |
| Verification | Tests, independent calculation paths, audit execution and reported outputs | Read assertions, reproduce known examples and investigate discrepancies yourself |
| Documentation | README, guides, exercises/solutions, resume wording and this audit | Practice answers without AI and record your actual review/modifications |
| Publication | Local Git commit and CI configuration; Grok publication prompt below | Review destination/public content and verify any eventual GitHub/cloud result |

No student manual review, exercise completion, stakeholder interviews or independent debugging is asserted. AI-assisted automated agreement is not independent human approval. Priority preparation: (1) recalculate the six KPIs on the five-shade fixture and one actual product; (2) reproduce 6,818 unsafe annotation-join rows versus the correct 6,816; (3) trace the app/filter/export path and deliver the five-minute demo without reading the guide. The existing learning materials contain 45 interview Q&A and 45 exercises.

## Appendix: prompt for Grok to publish the project

Replace the repository placeholder. Grok must run in an environment with filesystem/Git tools and existing GitHub authentication; a model API call alone cannot push a repository.

```text
Publish my completed ShadeIQ project to this public GitHub repository:
<PASTE YOUR GITHUB REPOSITORY URL>

Local project directory:
/Users/harshini_1/Documents/Codex/2026-12-03/files-pasted-by-the-user-you-2/outputs/ShadeIQ

I authorize committing and pushing this project to that repository.

1. Inspect Git status, branch, remotes, README and FINAL_PROJECT_AUDIT.md.
2. Preserve the implementation and audit limitations. Add no features and make no unverified Tableau, deployment, business-impact or personal-contribution claims.
3. Include source, SQL, permitted data, attribution/license notices, documentation, screenshots, tests and the audit. Exclude virtual environments, caches, credentials, tokens and temporary files.
4. Use existing authentication without printing or committing credentials. Identify any missing repository information or authentication explicitly.
5. Confirm the destination matches the supplied URL. Preserve remote work; never force-push, delete branches or overwrite unrelated files.
6. Commit intended project files with a descriptive message and push to the appropriate branch. Resolve ordinary integration issues without changing analytical behavior.
7. Verify that the pushed commit exists on GitHub and the repository is public. If it is private, stop and report that instead of changing visibility.
8. Return the repository URL, branch, commit SHA, verification results and remaining issues. Report success only after a successful push and remote verification.

If filesystem/Git execution is unavailable, state that limitation and provide exact terminal commands; do not pretend to push.
```
