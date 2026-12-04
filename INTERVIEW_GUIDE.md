# ShadeIQ interview guide

This guide describes the completed implementation. **[PERSONALIZE]** means you must supply your own motivation or experience; **[PRACTICE]** means reproduce and explain the result yourself before using first-person interview language. AI generated this project in the Codex session; automated checks are not a substitute for your review.

## Project, stakeholders and business purpose

ShadeIQ is a local business intelligence app that distinguishes the size of a sampled complexion assortment from its digital lightness breadth. A retailer assortment manager could shortlist lines for investigation; a product strategy analyst could compare competitors; a global research manager could plan more representative local research. These are hypothetical stakeholders. No buying decision, real client or organizational adoption is claimed.

**[PERSONALIZE]** Connect your stated interest in makeup, fashion and consumer behavior with your data science studies. Explain what surprised you in the actual data rather than memorizing an invented personal development story. For a strategy/technology/globalization interview, the transferable competencies are requirements translation, source reconciliation, reusable SQL reporting, an understandable AI-assisted tool and caution across different markets. This project does not analyze Apple Services, localization budgets or translation quality.

## Architecture from end to end

1. `python -m src.pipeline` verifies pinned raw-file hashes (or downloads missing originals). No paid API, account, cloud service or new web scraping is needed.
2. pandas loads the CSVs as text, profiles the original records, normalizes compatible fields and computes HSL from hex. Annotation keys are aggregated before a validated join.
3. `build_database` inserts source-scoped dimensions with primary/foreign keys, then uses SQL `UNION ALL` to retain both cleaned samples. A joined `observations` view supplies readable names.
4. Streamlit caches the joined observations by database modification time. Sidebar widgets filter one DataFrame. Each rerun registers that frame in an in-memory DuckDB connection as `active`.
5. Twelve `.sql` analytical files aggregate the exact filtered rows. Plotly renders their outputs. The swatch grid, histogram and individual swatch spectra display observation-level data rather than hidden aggregate calculations.
6. A separate pandas implementation, raw-file audits and pytest verify the outputs. CSV reports and data-quality artifacts make those checks reviewable.

The local persistent DuckDB holds the schema and observations. The separate in-memory DuckDB per rerun is a small, deliberate way to reuse SQL against widget-filtered rows without constructing dynamic SQL strings or changing the persistent database. It is suitable for 7,441 rows. This is not a distributed service.

## Understanding the data

2018 has 625 swatches from 36 brands and 39 lines across sampled US, Nigerian, Japanese and Indian assortments. Collection was May 2018. Brand website swatches and Photoshop Lab measurements were published by The Pudding. There are no shade names or source shade IDs. A generated source row reference must never be described as a shade name.

2021 has 6,816 swatches, 107 brands and 328 lines, collected from US Sephora on January 11 and Ulta on January 18. It includes multiple complexion product types, not just liquid foundation. The publishers extracted names from descriptions/alt text, consolidated retailer duplicates and extracted image colors with R. ShadeIQ uses their final files. Some out-of-stock products remain.

The 5,307-row naming file is annotation data. Two repeated URL/image keys collapse to 5,305 unique annotated observations; category sets overlap. It adds columns, not more shades. Source word names are missing on 1,861 2021 rows. Names from one file do not automatically overwrite names in another.

Cleaning collapses whitespace, preserves nulls, normalizes #RRGGBB, keeps all source fields and derives compatible HSL. Brand keys use casefolded names within a source; there are no fuzzy cross-year aliases. Product keys include source, brand and market. Original 2018 Lab L and 2021 HSL lightness remain source-specific. Missing hex would become null lightness, not black; none of the actual observation colors are missing/invalid.

Four exact excess 2018 rows are retained and flagged because the source cannot prove whether identical swatches represent the same shade. Distinct shades can share a hex. The candidate repeat key includes source/product, shade label, hex, URL and image; exact raw repeats have their own flag because 2018 generated row labels are unique. Review flags rather than treating them as automatic deletion instructions.

Different selection rules, geography, dates and product types prevent direct growth comparisons. A combined view means pooled historical observations with source-scoped identities. It does not count matched global entities or establish change.

## Python and pandas fundamentals in this code

A CSV is a table stored as comma-separated text. `pd.read_csv(..., dtype="string")` creates a DataFrame, a labeled two-dimensional table. Text loading protects labels such as leading zeros. The raw profiler separately infers numeric types to describe the original data. Analytical columns become explicit floats, integers or Booleans before DuckDB insertion.

`frame[frame.source_id.isin(sources)]` selects rows whose source is selected. `.between(low, high)` is inclusive. Missing swatches are added to the filter only when the checkbox is selected. `.copy()` makes ownership clear when assigning derived columns. `.groupby("product_id").size()` counts rows per product; `.nunique()` counts distinct non-null IDs; `.agg()` combines summaries. `reindex(BINS, fill_value=0)` deliberately restores empty bins.

`merge(..., validate="one_to_one")` refuses a join with repeated keys on either side. `con.register("filtered_frame", frame)` exposes the DataFrame to DuckDB. `.execute(sql).df()` runs SQL and returns another DataFrame. The connection is closed after each app rerun.

## SQL fundamentals

SQL is a language for selecting, filtering, joining and aggregating tables. DuckDB is an embedded analytical database: the app imports it as a library and can use a local file or memory, without a database server. It fits this project's modest data and group-by queries.

A primary key uniquely identifies one row (e.g., observation_id). A foreign key points to a valid dimension row (e.g., product_id). PK/FK constraints catch broken relationships but do not by themselves prove semantic correctness; the join view also checks product-brand agreement, and the pipeline audits source relationships.

`INNER JOIN` keeps matching rows and can hide unmatched facts; `LEFT JOIN` keeps all left rows, which is useful for missing-relationship audits and zero-count bins. Either can multiply rows if a key repeats on the right. `UNION ALL` stacks compatible rows and retains repeats; `UNION` would remove identical selected rows and could erase legitimate observations.

`WHERE` filters rows before aggregation. `GROUP BY` defines one result row per group; this project uses DuckDB's `GROUP BY ALL` shorthand to group the selected non-aggregate columns. `HAVING` filters groups after aggregation, e.g., at least five valid swatches. `COUNT(*)` counts rows; `COUNT(column)` ignores nulls. `SUM` adds values, `AVG` calculates a mean, `MIN/MAX` give endpoints. `CASE WHEN` is an if/else expression. A CTE (`WITH ... AS`) names an intermediate result for readability. Window functions aggregate or rank across related rows without collapsing each row: `SUM(shades) OVER (...)`, `DENSE_RANK()`.

Read [SQL_GUIDE.md](SQL_GUIDE.md) for every actual query and line-by-line annotations. Start with kpis, shade_distribution, product_comparison, sparse_bins and naming_patterns. Do not claim SQL was added just for a résumé: the displayed aggregate tables/charts run these files on each filter scope.

## Dashboard development

Streamlit reruns Python when a widget changes. A session-state key preserves a widget's selection. The sidebar resets its filter keys via a callback; dependent selections are intersected with their current valid options. A radio selects a page-render function in pages/. Empty dataset selection creates a clear empty state, not a crash. The quality page still displays global build evidence even with no observations selected.

Plotly creates interactive figures with hover, pan, zoom and download. Bars compare sizes, histograms show distribution shape, a scatter compares count and span, swatch spectra expose individual values, and the naming heatmap compares category shares within bins. The swatch grid is explicitly an evenly spaced display sample; calculations still use every filtered observation. Competitive selections control selected bars/table/export while the scatter retains the globally filtered population, as its caption explains.

Six KPI cards come from one SQL row, avoiding mixed denominators. Coverage counts nonempty bins / five. Balance is `100*(1-sum(abs(p_i-.2))/1.6)`. Equal five-bin shares produce 100; a single-bin population produces 0. Null denominators become NULL in SQL and “—” in the UI. The uniform baseline is an arbitrary descriptive reference, not a model of customer skin-tone frequencies.

## Quality, reconciliation and responsible AI use

Reconciliation compares expected and actual results computed in different paths. Here SQL is compared with a separate pandas KPI calculation, direct group counts, independent naming membership loops, raw-file row/identity audits and CSV round trips. Tests also use a manually known five-shade example: A has black/20, B has 40/60/100; there are 5 observations, 2 brands, 2 products, average 2.5, coverage 100 and balance 100.

A unit test checks a small known behavior. pytest discovers test_ functions, runs assertions and reports failures. Parameterization runs several explicit examples, such as exact lightness boundaries. Integration tests inspect the real database and reports. Streamlit AppTest simulates pages and widgets; actual browser inspection complements it, because the simulated tests did not reveal the original card truncation.

One actual test failure found that stripping every leading # accepted ##FFFFFF. The validator now removes only one optional #. Do not claim you personally found that bug; say it was discovered in the AI-assisted session's automated test run until you reproduce it. Other documented fixes include card layout and annotation join protection.

To review AI code, read requirements first, calculate a small expected example on paper, inspect join keys and NULL handling, run tests, compare independent results, inspect browser filters, and explain what remains unverified. Automated agreement can still share a conceptual error. Human review and field evidence remain necessary.

## Interpreting findings for decisions

A KPI is a defined measure tied to a decision, not just an attractive number. Translate “is this assortment broad?” into count, span, coverage, category shares and scope limitations. Large assortment counts do not guarantee a broad spectrum. MAC's 2021 Studio Fix Fluid line has 63 observations and a 63.5 HSL-point span; Morphe Fluidity has 60 and a 72.5-point span. This is an observed counterexample to monotonic count-to-span reasoning, not a causal model.

The 2021 60–<80 bin contains 3,432/6,816 = 50.35% of valid swatches. This is not a customer demographic or demand share. The May 2018 sample means differ by market, but unequal selection rules prevent national conclusions. Sparse/absent bins are investigation prompts requiring current inventories, user needs, undertone coverage and wear tests.

Correlation means two variables move together in a sample; causation means changing one causes the other. Neither a scatterplot nor historical swatches establishes that adding shades causes inclusivity, revenue or customer satisfaction. Digital HSL cannot cover formulation, undertones, accessibility, pricing, distribution or wear performance.

## 30-second explanation [PRACTICE, PERSONALIZE]

“ShadeIQ is a beauty assortment dashboard exploring whether more shades also means broader digital shade coverage. It combines 625 historical international foundation observations with a separate 6,816-row US complexion sample. The app uses pandas, DuckDB SQL, Streamlit and Plotly, with six transparent KPIs and independent validation. I used AI assistance to create the implementation and am reviewing the code and calculations myself. The findings support questions for further research, not claims about sales or real-world inclusivity.”

## 90-second walkthrough [PRACTICE]

“Beauty interests me, and I wanted a practical analytics problem where the definition of diversity needs care. ShadeIQ serves hypothetical assortment, strategy and market-research stakeholders. I started from two published Pudding datasets. They differ in geography, period and product scope, so the app defaults to source-specific analysis and preserves provenance in every observation.

The pipeline profiles raw files, normalizes colors and compatible fields, preserves ambiguous repeats, and creates a DuckDB schema. SQL powers six KPIs and the aggregate visualizations. Four pages cover the market sample, actual swatches, competitor comparisons and data quality. One useful example is that the largest sampled 2021 line has more observations but a narrower HSL span than another large line.

The quality work matters as much as the charts: manually known test fixtures, SQL-versus-pandas checks, join cardinality audits and export reconciliation. I can show the actual results rather than simply trust generated code. Before a retailer acted, I would need current assortment, undertone and customer evidence. This demonstrates how I approach a stakeholder question, build a lightweight AI-assisted reporting tool, and communicate its limits.”

## Five-minute technical walkthrough [PRACTICE]

**0:00–1:00 — decision and data.** Introduce the distinction between assortment size and digital breadth. Explain the three hypothetical stakeholders and their decisions. State the exact dataset counts, collection dates and scope. The 2018 sample is purposive and international; 2021 is US retailer complexion products. Explain why combining records is useful but temporal growth comparisons are invalid. Show source citations and pinned file hashes. Mention that the naming file is an annotation supplement, not an additional sample.

**1:00–2:00 — cleaning and keys.** Open clean_data.py. Explain CSV text loading, whitespace normalization, nulls and hex validation. Derive the HSL formula with black, white and red: black 0, white 100, pure red 50. Explain why this measures digital appearance, not actual skin tone or Lab L*. Show the five equal-width bins and the inclusive final boundary. Describe source-scoped brand/product keys and row-based observation IDs. Explain the four ambiguous repeated 2018 rows, and why deleting equal hex values would be wrong. Then show how category sets are combined on URL/image keys before a one-to-one join.

**2:00–3:00 — database and calculations.** Open schema.sql. Trace observation foreign keys into dimensions, then show the observations view. Explain INNER JOIN and why orphan audits matter. Explain UNION ALL as row stacking with source preserved. Open kpis.sql: count observations/brands/products in one CTE, build all five bins in another, left-join actual shades, then calculate averages, coverage and normalized L1 balance. Explain NULLIF and CASE WHEN for empty denominators. Open product_comparison.sql and trace per-product endpoints and distributions. Explain why two endpoint extremes alone do not prove complete coverage.

**3:00–4:00 — app and stakeholder insight.** Change dataset, brand, product and HSL filters and show that the six cards change together. Explain that one filtered DataFrame becomes the active SQL view per rerun. Visit the spectrum page and hover over a real swatch. Show the selected product spectra. Visit competition and compare MAC and Morphe in the 2021 sample: 63 versus 60 observations, but about 63.5 versus 72.5 HSL-point spans. Download the comparison CSV and explain that it uses the same SQL output as the table. Distinguish global filters from comparison-panel choices.

**4:00–5:00 — verification and limits.** Visit Data Quality. Show original and retained counts, zero invalid hex, flagged repeats, 5,305 unique annotation keys and unchanged join cardinality. Open a hand-known five-shade test, the actual pytest report and reconciliation CSV. Explain the real double-# validation bug and card truncation fixed during development. Say clearly that AI generated implementation and automated checks ran, while your personal review must still happen. End with a research recommendation: audit current product availability, undertones and user requirements before interpreting a sparse bin as unmet need. Be ready to explain any formula without reading it from the screen.

## Dashboard demonstration script [PRACTICE]

1. Start with 2021 Market Overview: point to 6,816, 107, 328; define observation and source scope.
2. Explain the 60–<80 concentration and the difference between pooled 100% coverage and per-product coverage.
3. Visit Shade Spectrum Analytics, hover a swatch, inspect a product spectrum and explain the grid display sample.
4. Visit Competitive Intelligence; choose MAC Studio Fix Fluid and Morphe Fluidity using the brand/product controls. Compare counts and spans, inspect sparse bins, download the report.
5. Reset and choose only 2018. Show the four sampled markets and explain why unequal selection limits conclusions.
6. Open Quality; show reconciliation, duplicates, join integrity and the stored test evidence. Finish by stating the next evidence required.

## Interview questions and grounded answers

### 1. Why this project?

[PERSONALIZE] Connect your actual beauty interests and data science studies to the question of assortment size versus breadth. Do not invent user research.

### 2. What problem does it solve?

It makes sampled assortment counts, digital lightness distributions and potential gaps inspectable in one local reporting app.

### 3. Who are the stakeholders?

Hypothetical retailer assortment manager, product strategy analyst and global market research manager; they are not actual clients.

### 4. What are the exact data sizes?

625 × 10 in the 2018 primary file; 6,816 × 13 in 2021; 5,307 × 9 annotation rows representing 5,305 unique swatches.

### 5. What does one row mean?

A published shade/swatch observation, not a sale, customer, unique color or verified unique shade identity.

### 6. Which markets are covered?

2018 selected US, Nigeria, Japan and India assortments; 2021 US Sephora and Ulta only.

### 7. How were the datasets collected?

2018 brand-website swatches for selected lines; 2021 publisher Playwright collection and R color extraction. ShadeIQ downloads final CSVs and does no retailer scraping.

### 8. Can you claim market growth?

No. Period, sampling, geography and product scope differ; records lack reliable longitudinal product IDs.

### 9. Why DuckDB?

Embedded analytical SQL, direct pandas registration and local persistence fit this small dataset without a server.

### 10. What is a primary key?

A unique row identifier. Observation IDs combine source and original data-row reference through deterministic hashing.

### 11. What is a foreign key?

A relationship requiring a referenced dimension ID to exist, such as a fact product_id in products.

### 12. Why can joins inflate totals?

Repeated right-hand keys create multiple matches per left row. The naming join aggregates keys and validates one-to-one cardinality first.

### 13. INNER versus LEFT JOIN?

INNER keeps matches; LEFT retains unmatched left records. The fact view uses INNER, and audits/zero-bin queries use LEFT.

### 14. Why UNION ALL?

To append compatible observations while preserving source and legitimate repeats; it avoids inventing cross-year matches.

### 15. WHERE versus HAVING?

WHERE filters source rows; HAVING filters grouped results, such as lines with at least five valid swatches.

### 16. What is a CTE?

A named intermediate SQL result. Product comparison separates product counts, bin counts and deviations into readable stages.

### 17. Where are window functions used?

Distribution percentages use a total across rows; sparse bins use per-product totals; brand_product_leaders uses DENSE_RANK.

### 18. How are brand names normalized?

Whitespace collapses and keys casefold names within source; there are no undocumented cross-year fuzzy matches.

### 19. Why not delete duplicate hex values?

Distinct shades can share a digital color. The source lacks enough 2018 identity information to prove repeated rows are redundant shades.

### 20. How are missing names handled?

NULL stays NULL; the UI falls back to specific label/description or an explicit unnamed source-row reference.

### 21. What is HSL lightness?

The midpoint of maximum and minimum normalized RGB channels, multiplied by 100. It is a digital appearance proxy.

### 22. Why recompute it?

2018 uses Lab while 2021 provides HSL. A common hex-derived formula avoids mixing incompatible lightness models.

### 23. How were bins chosen?

Transparent equal-width intervals of 20, with 100 included in the final bin. They are not validated skin-tone categories.

### 24. What are the six KPIs?

Observation count, distinct source-scoped brands and lines, observations per represented line, five-bin coverage and distribution balance.

### 25. How is the mean calculated?

Filtered observation count / represented product-line count; it equals an unweighted average of each represented line’s filtered count.

### 26. Explain balance without jargon.

Compare each bin share with 20%, add absolute differences, divide by the maximum possible difference 1.6, then subtract from one and multiply by 100.

### 27. Is balance an inclusivity score?

No. Uniform digital bins are a descriptive reference; real inclusivity also involves undertones, access, formulation, price and customers.

### 28. How do you prevent division by zero?

SQL NULLIF/CASE and pandas explicit denominator checks return undefined values; the UI displays a dash or an empty state.

### 29. How does Streamlit update cards?

Widgets rerun app.py, one shared filter produces active rows, and kpis.sql recalculates all six from those same rows.

### 30. Why these charts?

Bars compare size, histogram shows shape, scatter separates size and span, real swatches expose values and the heatmap shows naming memberships.

### 31. Does the swatch grid show every shade?

No. It explicitly displays up to 120/240/480/960 evenly spaced sorted observations; calculations use all filtered rows.

### 32. What does sparse mean?

Less than 10% of a line’s valid swatches in one bin; absent means zero. This is a documented investigation threshold, not proof of demand.

### 33. What is reconciliation?

Comparing independently calculated expected values with actual outputs, recording scope, metric and pass/fail.

### 34. How are AI calculations verified?

Hand-known fixtures, SQL-versus-pandas metrics, raw-file counts, naming membership checks, schema/join audits and CSV round trips; personal review still remains.

### 35. Name an actual bug.

The first pytest run found that lstrip accepted ##FFFFFF. Removing at most one # fixed it. [PRACTICE] Reproduce this locally before discussing it as your experience.

### 36. What did browser inspection add?

It exposed truncated six-across KPI labels/values that runtime tests missed. Cards now occupy two rows of three.

### 37. What is one real finding?

2021 MAC Studio Fix Fluid has 63 observations and about a 63.5-point span; Morphe Fluidity has 60 and about a 72.5-point span.

### 38. What recommendation follows?

Investigate product breadth and current undertones/inventory before using shade count alone to shortlist assortments.

### 39. How is globalization relevant?

It requires preserving market context, source methodology and local differences while resisting unsupported national or trend claims.

### 40. How are naming categories interpreted?

They are overlapping publisher-assigned annotations. Percentages use annotated swatches within each bin and may sum above 100% across categories.

### 41. Did you write all the code yourself?

[PERSONALIZE] AI generated this implementation in the session. Explain the parts you have since reviewed, modified and reproduced yourself; do not claim unperformed manual work.

### 42. What remains to improve?

Representative current samples, reliable product matching, sensitivity to bins and more browser/accessibility review. New evidence is needed before business impact claims.

### 43. How would you publish it?

Review code/tests, push the folder to your GitHub repository and configure Streamlit Community Cloud with app.py and Python 3.12. No public deployment has been performed.

### 44. How would you reconcile a suspicious export?

Read the CSV, group underlying filtered observations independently by product ID and compare counts/spans/coverage/balance and the export total.

### 45. Can automated tests prove the analysis is unbiased?

No. Tests prove selected behaviors against explicit expectations. Sampling, conceptual definitions and real-world validity still require human review and better evidence.

## Five challenging follow-ups

1. **Could one extreme swatch inflate span?** Yes. Inspect the spectrum and counts; a span alone misses internal gaps and swatch artifacts.
2. **Why is uniform balance a questionable target?** Equal HSL intervals do not map to population frequencies, perception, undertones or demand. It is a reference distribution only.
3. **Would deduplicating 2018 change results?** It would reduce 625 to 621 observations under an unproven rule. Run a labeled sensitivity analysis, keeping the retained baseline and explaining identity uncertainty.
4. **Why does the annotation count exceed nonmissing names in allShades?** The annotation file has additional naming information and two repeated keys. Preserve provenance instead of silently treating the two counts as identical.
5. **Could SQL and pandas agree and still be wrong?** Yes: shared definitions or bad source assumptions can affect both. Hand examples, raw inspection, stakeholder review and scope limitations address different risks.
