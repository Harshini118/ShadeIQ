# SQL guide: queries that power ShadeIQ

The application registers the already filtered DataFrame as the DuckDB view `active`. These files are executed at runtime; they are not decorative résumé examples. To try one against all data:

```python
from src.database import Analytics,read_observations
engine=Analytics(read_observations())
print(engine.query('product_comparison'))
engine.close()
```

For each query, read its business purpose, code, then line annotations. A line is often part of a larger clause; read its continuation before interpreting it. All source scope and missing-value rules are in KPI_DEFINITIONS.md and DATA_SOURCES.md.

## kpis.sql — Six cards from one filter scope

counts collects shared denominators; bins supplies every category; distribution preserves zero categories; the final row derives the six measures. Empty products/valid colors return undefined ratios.

```sql
-- Six filtered KPIs. NULL means the denominator is zero.
WITH counts AS (
 SELECT COUNT(*) AS observations, COUNT(DISTINCT brand_id) AS brands,
 COUNT(DISTINCT product_id) AS products, COUNT(hsl_lightness) AS valid FROM active
), bins AS (SELECT unnest(['0–<20','20–<40','40–<60','60–<80','80–100']) AS bin),
distribution AS (
 SELECT bins.bin, COUNT(a.observation_id) AS n FROM bins
 LEFT JOIN active a ON a.lightness_bin=bins.bin GROUP BY bins.bin
)
SELECT observations, brands, products, observations*1.0/NULLIF(products,0) AS avg_shades,
 CASE WHEN valid>0 THEN 100.0*(SELECT COUNT(*) FROM distribution WHERE n>0)/5 END AS category_coverage,
 CASE WHEN valid>0 THEN 100*(1-(SELECT SUM(ABS(n*1.0/valid-0.2)) FROM distribution)/1.6) END AS balance
FROM counts;
```

- **Line 1:** `-- Six filtered KPIs. NULL means the denominator is zero.` — Comment explaining the business scope; SQL does not execute it.
- **Line 2:** `WITH counts AS (` — Begin a named CTE, a temporary result used by the remaining query.
- **Line 3:** `SELECT COUNT(*) AS observations, COUNT(DISTINCT brand_id) AS brands,` — Count distinct source-scoped entity IDs (and any other selected measures); repeated observations do not create extra entities.
- **Line 4:** `COUNT(DISTINCT product_id) AS products, COUNT(hsl_lightness) AS valid FROM active` — Count distinct source-scoped entity IDs (and any other selected measures); repeated observations do not create extra entities.
- **Line 5:** `), bins AS (SELECT unnest(['0–<20','20–<40','40–<60','60–<80','80–100']) AS bin),` — Create the fixed five-bin reference table, so bins with zero observations still exist in later joins.
- **Line 6:** `distribution AS (` — Open the next named intermediate result to separate one analytical step from the next.
- **Line 7:** `SELECT bins.bin, COUNT(a.observation_id) AS n FROM bins` — Count matched observations, not COUNT(*), so unmatched left-join bins correctly remain zero.
- **Line 8:** `LEFT JOIN active a ON a.lightness_bin=bins.bin GROUP BY bins.bin` — Keep every left-hand row, attach matches on the stated keys, and allow missing matches to remain NULL.
- **Line 9:** `)` — Close this intermediate result; the next CTE or final SELECT follows.
- **Line 10:** `SELECT observations, brands, products, observations*1.0/NULLIF(products,0) AS avg_shades,` — Calculate average shades per represented line; NULLIF returns NULL when no product is represented.
- **Line 11:** `CASE WHEN valid>0 THEN 100.0*(SELECT COUNT(*) FROM distribution WHERE n>0)/5 END AS category_coverage,` — Return coverage only when the valid-color denominator is positive; each represented bin contributes 20 percentage points.
- **Line 12:** `CASE WHEN valid>0 THEN 100*(1-(SELECT SUM(ABS(n*1.0/valid-0.2)) FROM distribution)/1.6) END AS balance` — When valid colors exist, scale the L1 deviation from equal shares by its maximum 1.6, and convert to balance percent; otherwise NULL.
- **Line 13:** `FROM counts;` — Read this intermediate/table result as the input to the current SELECT.

## brand_rankings.sql — Which sampled brands have the most observations?

One group per source-scoped brand; average_shades is observations divided by represented product lines. Ranking is sample size, not brand performance.

```sql
-- Source-specific assortment size, not sales or demand.
SELECT source_id, collection_year, brand_id, brand, COUNT(*) AS shades,
 COUNT(DISTINCT product_id) AS product_lines,
 COUNT(*)*1.0/COUNT(DISTINCT product_id) AS average_shades
FROM active GROUP BY ALL ORDER BY shades DESC, brand;
```

- **Line 1:** `-- Source-specific assortment size, not sales or demand.` — Comment explaining the business scope; SQL does not execute it.
- **Line 2:** `SELECT source_id, collection_year, brand_id, brand, COUNT(*) AS shades,` — Count retained rows at the current product or brand grouping level.
- **Line 3:** `COUNT(DISTINCT product_id) AS product_lines,` — Count distinct source-scoped entity IDs (and any other selected measures); repeated observations do not create extra entities.
- **Line 4:** `COUNT(*)*1.0/COUNT(DISTINCT product_id) AS average_shades` — Count distinct source-scoped entity IDs (and any other selected measures); repeated observations do not create extra entities.
- **Line 5:** `FROM active GROUP BY ALL ORDER BY shades DESC, brand;` — Aggregate at these grouping keys; GROUP BY ALL is DuckDB shorthand for all selected non-aggregate expressions.

## shade_distribution.sql — Where are valid swatches concentrated?

All five bins form the left side; unmatched bins count zero. A window total supplies the percentage denominator, including all valid swatches and excluding unknown colors.

```sql
-- Missing swatches excluded from percentage denominator.
WITH bins AS (SELECT unnest(['0–<20','20–<40','40–<60','60–<80','80–100']) AS bin),
counts AS (SELECT bins.bin, COUNT(a.observation_id) AS shades FROM bins
 LEFT JOIN active a ON a.lightness_bin=bins.bin GROUP BY bins.bin)
SELECT bin, shades, 100.0*shades/NULLIF(SUM(shades) OVER (),0) AS percent
FROM counts ORDER BY bin;
```

- **Line 1:** `-- Missing swatches excluded from percentage denominator.` — Comment explaining the business scope; SQL does not execute it.
- **Line 2:** `WITH bins AS (SELECT unnest(['0–<20','20–<40','40–<60','60–<80','80–100']) AS bin),` — Create the fixed five-bin reference table, so bins with zero observations still exist in later joins.
- **Line 3:** `counts AS (SELECT bins.bin, COUNT(a.observation_id) AS shades FROM bins` — Count matched observations, not COUNT(*), so unmatched left-join bins correctly remain zero.
- **Line 4:** `LEFT JOIN active a ON a.lightness_bin=bins.bin GROUP BY bins.bin)` — Keep every left-hand row, attach matches on the stated keys, and allow missing matches to remain NULL.
- **Line 5:** `SELECT bin, shades, 100.0*shades/NULLIF(SUM(shades) OVER (),0) AS percent` — Calculate percent of all valid binned observations using the window sum; return NULL if there are none.
- **Line 6:** `FROM counts ORDER BY bin;` — Sort output for the displayed business ranking; ordering changes presentation, not totals.

## product_comparison.sql — How does size differ from breadth?

products summarizes each represented line; bin_counts expands to five rows per product; deviations sums distance from 20% per bin; the final join adds span, coverage and balance. This output is reused by the table and CSV export.

```sql
-- Shared calculation for competitive charts and CSV export.
WITH products AS (
 SELECT source_id, collection_year, brand_id, brand, product_id, product, market,
 COUNT(*) AS shades, COUNT(hsl_lightness) AS valid_swatches,
 MIN(hsl_lightness) AS minimum_lightness, MAX(hsl_lightness) AS maximum_lightness,
 COUNT(DISTINCT lightness_bin) AS represented_bins FROM active GROUP BY ALL
), bins AS (SELECT unnest(['0–<20','20–<40','40–<60','60–<80','80–100']) AS bin),
bin_counts AS (
 SELECT p.product_id, bins.bin, COUNT(a.observation_id) AS n
 FROM products p CROSS JOIN bins LEFT JOIN active a
 ON a.product_id=p.product_id AND a.lightness_bin=bins.bin GROUP BY ALL
), deviations AS (
 SELECT c.product_id, SUM(ABS(c.n*1.0/NULLIF(p.valid_swatches,0)-0.2)) AS deviation
 FROM bin_counts c INNER JOIN products p ON c.product_id=p.product_id GROUP BY c.product_id
)
SELECT p.*, maximum_lightness-minimum_lightness AS lightness_span,
 CASE WHEN valid_swatches>0 THEN represented_bins*20.0 END AS category_coverage,
 CASE WHEN valid_swatches>0 THEN 100*(1-deviation/1.6) END AS balance
FROM products p LEFT JOIN deviations d ON p.product_id=d.product_id
ORDER BY shades DESC, brand, product;
```

- **Line 1:** `-- Shared calculation for competitive charts and CSV export.` — Comment explaining the business scope; SQL does not execute it.
- **Line 2:** `WITH products AS (` — Begin a named CTE, a temporary result used by the remaining query.
- **Line 3:** `SELECT source_id, collection_year, brand_id, brand, product_id, product, market,` — Choose the fields and aggregate expressions for this step, preserving the documented observation/product/bin grain.
- **Line 4:** `COUNT(*) AS shades, COUNT(hsl_lightness) AS valid_swatches,` — Count retained rows at the current product or brand grouping level.
- **Line 5:** `MIN(hsl_lightness) AS minimum_lightness, MAX(hsl_lightness) AS maximum_lightness,` — Compute valid digital-lightness endpoints; span is maximum minus minimum and does not prove internal coverage.
- **Line 6:** `COUNT(DISTINCT lightness_bin) AS represented_bins FROM active GROUP BY ALL` — Count represented non-null bins; grouping retains a separate summary per product.
- **Line 7:** `), bins AS (SELECT unnest(['0–<20','20–<40','40–<60','60–<80','80–100']) AS bin),` — Create the fixed five-bin reference table, so bins with zero observations still exist in later joins.
- **Line 8:** `bin_counts AS (` — Open the next named intermediate result to separate one analytical step from the next.
- **Line 9:** `SELECT p.product_id, bins.bin, COUNT(a.observation_id) AS n` — Count matched observations, not COUNT(*), so unmatched left-join bins correctly remain zero.
- **Line 10:** `FROM products p CROSS JOIN bins LEFT JOIN active a` — Keep every left-hand row, attach matches on the stated keys, and allow missing matches to remain NULL.
- **Line 11:** `ON a.product_id=p.product_id AND a.lightness_bin=bins.bin GROUP BY ALL` — Match only the specified product/bin keys; grouping collapses matched shade rows to their intended grain.
- **Line 12:** `), deviations AS (` — Open the next named intermediate result to separate one analytical step from the next.
- **Line 13:** `SELECT c.product_id, SUM(ABS(c.n*1.0/NULLIF(p.valid_swatches,0)-0.2)) AS deviation` — Sum absolute differences between the five observed bin shares and 0.2; NULLIF protects products with no valid colors.
- **Line 14:** `FROM bin_counts c INNER JOIN products p ON c.product_id=p.product_id GROUP BY c.product_id` — Keep matching key relationships; the intended key cardinality must be verified to avoid multiplying rows.
- **Line 15:** `)` — Close this intermediate result; the next CTE or final SELECT follows.
- **Line 16:** `SELECT p.*, maximum_lightness-minimum_lightness AS lightness_span,` — Return product fields and derived span/coverage/balance while keeping the product identity attached.
- **Line 17:** `CASE WHEN valid_swatches>0 THEN represented_bins*20.0 END AS category_coverage,` — Return coverage only when the valid-color denominator is positive; each represented bin contributes 20 percentage points.
- **Line 18:** `CASE WHEN valid_swatches>0 THEN 100*(1-deviation/1.6) END AS balance` — When valid colors exist, scale the L1 deviation from equal shares by its maximum 1.6, and convert to balance percent; otherwise NULL.
- **Line 19:** `FROM products p LEFT JOIN deviations d ON p.product_id=d.product_id` — Keep every left-hand row, attach matches on the stated keys, and allow missing matches to remain NULL.
- **Line 20:** `ORDER BY shades DESC, brand, product;` — Sort output for the displayed business ranking; ordering changes presentation, not totals.

## market_comparison.sql — How do 2018 sampled market assortments differ?

Only 2018 rows enter. Aggregate sample size, identities, mean and endpoints by derived market. This is not a national-market estimate.

```sql
-- Only the selected 2018 sample, not national estimates.
SELECT market, COUNT(*) AS observations, COUNT(DISTINCT brand_id) AS brands,
 COUNT(DISTINCT product_id) AS products, AVG(hsl_lightness) AS mean_lightness,
 MIN(hsl_lightness) AS minimum_lightness, MAX(hsl_lightness) AS maximum_lightness
FROM active WHERE collection_year=2018 GROUP BY market ORDER BY observations DESC;
```

- **Line 1:** `-- Only the selected 2018 sample, not national estimates.` — Comment explaining the business scope; SQL does not execute it.
- **Line 2:** `SELECT market, COUNT(*) AS observations, COUNT(DISTINCT brand_id) AS brands,` — Count distinct source-scoped entity IDs (and any other selected measures); repeated observations do not create extra entities.
- **Line 3:** `COUNT(DISTINCT product_id) AS products, AVG(hsl_lightness) AS mean_lightness,` — Count distinct source-scoped entity IDs (and any other selected measures); repeated observations do not create extra entities.
- **Line 4:** `MIN(hsl_lightness) AS minimum_lightness, MAX(hsl_lightness) AS maximum_lightness` — Compute valid digital-lightness endpoints; span is maximum minus minimum and does not prove internal coverage.
- **Line 5:** `FROM active WHERE collection_year=2018 GROUP BY market ORDER BY observations DESC;` — Apply the stated row-level scope before grouping (source/year, valid annotations or a nonzero denominator).

## sparse_bins.sql — Which product/bin portions deserve investigation?

Build five bins for every product, including absent bins; a partitioned window computes that product’s valid total and shares; CASE labels the explicit zero/<10% heuristic. A lightness filter may itself create gaps.

```sql
-- Explicit heuristic: zero or less than 10% of valid swatches.
WITH bins AS (SELECT unnest(['0–<20','20–<40','40–<60','60–<80','80–100']) AS bin),
products AS (SELECT DISTINCT source_id, brand, product_id, product, market FROM active),
counts AS (
 SELECT p.*, bins.bin, COUNT(a.observation_id) AS shades
 FROM products p CROSS JOIN bins LEFT JOIN active a
 ON p.product_id=a.product_id AND bins.bin=a.lightness_bin GROUP BY ALL
), proportions AS (
 SELECT *, SUM(shades) OVER (PARTITION BY product_id) AS valid,
 shades*1.0/NULLIF(SUM(shades) OVER (PARTITION BY product_id),0) AS share FROM counts
)
SELECT *, CASE WHEN shades=0 THEN 'Absent' WHEN share<0.10 THEN 'Sparse (<10%)' ELSE 'Present' END AS status
FROM proportions WHERE valid>0 ORDER BY brand, product, bin;
```

- **Line 1:** `-- Explicit heuristic: zero or less than 10% of valid swatches.` — Comment explaining the business scope; SQL does not execute it.
- **Line 2:** `WITH bins AS (SELECT unnest(['0–<20','20–<40','40–<60','60–<80','80–100']) AS bin),` — Create the fixed five-bin reference table, so bins with zero observations still exist in later joins.
- **Line 3:** `products AS (SELECT DISTINCT source_id, brand, product_id, product, market FROM active),` — Create one row per selected product identity/context before expanding it into five bins.
- **Line 4:** `counts AS (` — Open the next named intermediate result to separate one analytical step from the next.
- **Line 5:** `SELECT p.*, bins.bin, COUNT(a.observation_id) AS shades` — Count matched observations, not COUNT(*), so unmatched left-join bins correctly remain zero.
- **Line 6:** `FROM products p CROSS JOIN bins LEFT JOIN active a` — Keep every left-hand row, attach matches on the stated keys, and allow missing matches to remain NULL.
- **Line 7:** `ON p.product_id=a.product_id AND bins.bin=a.lightness_bin GROUP BY ALL` — Match only the specified product/bin keys; grouping collapses matched shade rows to their intended grain.
- **Line 8:** `), proportions AS (` — Open the next named intermediate result to separate one analytical step from the next.
- **Line 9:** `SELECT *, SUM(shades) OVER (PARTITION BY product_id) AS valid,` — Use a window to total bin counts within the product while preserving each bin row.
- **Line 10:** `shades*1.0/NULLIF(SUM(shades) OVER (PARTITION BY product_id),0) AS share FROM counts` — Divide by the valid per-product window total; NULLIF avoids a zero denominator and 1.0 forces fractional arithmetic.
- **Line 11:** `)` — Close this intermediate result; the next CTE or final SELECT follows.
- **Line 12:** `SELECT *, CASE WHEN shades=0 THEN 'Absent' WHEN share<0.10 THEN 'Sparse (<10%)' ELSE 'Present' END AS status` — Assign Absent at zero, Sparse below 10%, otherwise Present; this is a transparent investigation heuristic.
- **Line 13:** `FROM proportions WHERE valid>0 ORDER BY brand, product, bin;` — Apply the stated row-level scope before grouping (source/year, valid annotations or a nonzero denominator).

## narrow_products.sql — Which sufficiently observed lines have narrow endpoints?

Group by product and require at least five valid swatches with HAVING. Order span ascending to inspect narrow lines first. This threshold is documented and editable.

```sql
-- Five valid swatches minimum for this investigation list.
SELECT source_id, brand, product_id, product, market, COUNT(*) AS shades,
 COUNT(hsl_lightness) AS valid_swatches, MAX(hsl_lightness)-MIN(hsl_lightness) AS span
FROM active GROUP BY ALL HAVING COUNT(hsl_lightness)>=5 ORDER BY span, brand;
```

- **Line 1:** `-- Five valid swatches minimum for this investigation list.` — Comment explaining the business scope; SQL does not execute it.
- **Line 2:** `SELECT source_id, brand, product_id, product, market, COUNT(*) AS shades,` — Count retained rows at the current product or brand grouping level.
- **Line 3:** `COUNT(hsl_lightness) AS valid_swatches, MAX(hsl_lightness)-MIN(hsl_lightness) AS span` — Compute valid digital-lightness endpoints; span is maximum minus minimum and does not prove internal coverage.
- **Line 4:** `FROM active GROUP BY ALL HAVING COUNT(hsl_lightness)>=5 ORDER BY span, brand;` — Filter aggregated groups by the required number of valid swatches, then sort by increasing span.

## naming_patterns.sql — How do annotated naming categories vary by lightness?

Expand comma-separated multi-label categories, deduplicate observation/bin/category memberships, count all annotated valid shades by bin, and divide each category count by that denominator. These are overlapping memberships.

```sql
-- Multi-label annotations: category shares may sum above 100%.
WITH labels AS (
 SELECT observation_id, lightness_bin, TRIM(unnest(string_split(categories, ','))) AS category
 FROM active WHERE collection_year=2021 AND categories IS NOT NULL AND lightness_bin IS NOT NULL
), unique_labels AS (SELECT DISTINCT observation_id, lightness_bin, category FROM labels),
denominators AS (
 SELECT lightness_bin, COUNT(*) AS annotated_shades FROM active
 WHERE collection_year=2021 AND categories IS NOT NULL AND lightness_bin IS NOT NULL GROUP BY lightness_bin
)
SELECT l.lightness_bin, l.category, COUNT(*) AS memberships,
 MAX(d.annotated_shades) AS annotated_shades,
 COUNT(*)*100.0/MAX(d.annotated_shades) AS percent_within_bin
FROM unique_labels l INNER JOIN denominators d ON l.lightness_bin=d.lightness_bin
GROUP BY l.lightness_bin,l.category ORDER BY l.category,l.lightness_bin;
```

- **Line 1:** `-- Multi-label annotations: category shares may sum above 100%.` — Comment explaining the business scope; SQL does not execute it.
- **Line 2:** `WITH labels AS (` — Begin a named CTE, a temporary result used by the remaining query.
- **Line 3:** `SELECT observation_id, lightness_bin, TRIM(unnest(string_split(categories, ','))) AS category` — Split the publisher’s comma-separated categories into individual rows and trim whitespace.
- **Line 4:** `FROM active WHERE collection_year=2021 AND categories IS NOT NULL AND lightness_bin IS NOT NULL` — Apply the stated row-level scope before grouping (source/year, valid annotations or a nonzero denominator).
- **Line 5:** `), unique_labels AS (SELECT DISTINCT observation_id, lightness_bin, category FROM labels),` — Keep one row per observation, lightness bin and category, preventing repeated category labels from inflating counts.
- **Line 6:** `denominators AS (` — Open the next named intermediate result to separate one analytical step from the next.
- **Line 7:** `SELECT lightness_bin, COUNT(*) AS annotated_shades FROM active` — Choose the fields and aggregate expressions for this step, preserving the documented observation/product/bin grain.
- **Line 8:** `WHERE collection_year=2021 AND categories IS NOT NULL AND lightness_bin IS NOT NULL GROUP BY lightness_bin` — Apply the stated row-level scope before grouping (source/year, valid annotations or a nonzero denominator).
- **Line 9:** `)` — Close this intermediate result; the next CTE or final SELECT follows.
- **Line 10:** `SELECT l.lightness_bin, l.category, COUNT(*) AS memberships,` — Choose the fields and aggregate expressions for this step, preserving the documented observation/product/bin grain.
- **Line 11:** `MAX(d.annotated_shades) AS annotated_shades,` — Retain the shared bin denominator when grouping category membership rows.
- **Line 12:** `COUNT(*)*100.0/MAX(d.annotated_shades) AS percent_within_bin` — Divide distinct category memberships by the bin’s annotated-shade denominator, multiplied by 100.
- **Line 13:** `FROM unique_labels l INNER JOIN denominators d ON l.lightness_bin=d.lightness_bin` — Keep matching key relationships; the intended key cardinality must be verified to avoid multiplying rows.
- **Line 14:** `GROUP BY l.lightness_bin,l.category ORDER BY l.category,l.lightness_bin;` — Aggregate at these grouping keys; GROUP BY ALL is DuckDB shorthand for all selected non-aggregate expressions.

## data_quality.sql — Which quality issues remain inside this filter?

Conditional sums count missing fields and flagged repeat members within each source; these are not excess-row counts. The quality page separately reports original full-file metadata.

```sql
-- Counts within the current filter.
SELECT source_id, COUNT(*) AS retained_rows,
 SUM(CASE WHEN shade_name IS NULL THEN 1 ELSE 0 END) AS missing_word_names,
 SUM(CASE WHEN hex IS NULL THEN 1 ELSE 0 END) AS unavailable_hex,
 SUM(CASE WHEN hsl_lightness IS NULL THEN 1 ELSE 0 END) AS missing_lightness,
 SUM(CASE WHEN exact_repeat_flag THEN 1 ELSE 0 END) AS exact_repeat_members,
 SUM(CASE WHEN candidate_repeat_flag THEN 1 ELSE 0 END) AS candidate_repeat_members
FROM active GROUP BY source_id ORDER BY source_id;
```

- **Line 1:** `-- Counts within the current filter.` — Comment explaining the business scope; SQL does not execute it.
- **Line 2:** `SELECT source_id, COUNT(*) AS retained_rows,` — Choose the fields and aggregate expressions for this step, preserving the documented observation/product/bin grain.
- **Line 3:** `SUM(CASE WHEN shade_name IS NULL THEN 1 ELSE 0 END) AS missing_word_names,` — Count records satisfying this quality condition with 1/0 values; a repeat flag counts members rather than excess rows.
- **Line 4:** `SUM(CASE WHEN hex IS NULL THEN 1 ELSE 0 END) AS unavailable_hex,` — Count records satisfying this quality condition with 1/0 values; a repeat flag counts members rather than excess rows.
- **Line 5:** `SUM(CASE WHEN hsl_lightness IS NULL THEN 1 ELSE 0 END) AS missing_lightness,` — Count records satisfying this quality condition with 1/0 values; a repeat flag counts members rather than excess rows.
- **Line 6:** `SUM(CASE WHEN exact_repeat_flag THEN 1 ELSE 0 END) AS exact_repeat_members,` — Count records satisfying this quality condition with 1/0 values; a repeat flag counts members rather than excess rows.
- **Line 7:** `SUM(CASE WHEN candidate_repeat_flag THEN 1 ELSE 0 END) AS candidate_repeat_members` — Count records satisfying this quality condition with 1/0 values; a repeat flag counts members rather than excess rows.
- **Line 8:** `FROM active GROUP BY source_id ORDER BY source_id;` — Aggregate at these grouping keys; GROUP BY ALL is DuckDB shorthand for all selected non-aggregate expressions.

## source_summary.sql — What does the selected source scope contain?

One row per source/year. COUNT(hex) counts only validated non-null colors. Market and entity counts describe the sample and retain source-scoped keys.

```sql
-- Totals of observations; combined counts do not estimate unique global products.
SELECT source_id, collection_year, COUNT(*) AS observations,
 COUNT(DISTINCT brand_id) AS source_scoped_brands, COUNT(DISTINCT product_id) AS source_scoped_products,
 COUNT(DISTINCT market) AS sampled_markets, COUNT(hex) AS valid_hex
FROM active GROUP BY ALL ORDER BY collection_year;
```

- **Line 1:** `-- Totals of observations; combined counts do not estimate unique global products.` — Comment explaining the business scope; SQL does not execute it.
- **Line 2:** `SELECT source_id, collection_year, COUNT(*) AS observations,` — Count retained filtered rows, including ambiguous repeats; other selected fields define this group’s context.
- **Line 3:** `COUNT(DISTINCT brand_id) AS source_scoped_brands, COUNT(DISTINCT product_id) AS source_scoped_products,` — Count distinct source-scoped entity IDs (and any other selected measures); repeated observations do not create extra entities.
- **Line 4:** `COUNT(DISTINCT market) AS sampled_markets, COUNT(hex) AS valid_hex` — Count distinct source-scoped entity IDs (and any other selected measures); repeated observations do not create extra entities.
- **Line 5:** `FROM active GROUP BY ALL ORDER BY collection_year;` — Aggregate at these grouping keys; GROUP BY ALL is DuckDB shorthand for all selected non-aggregate expressions.

## retailer_summary.sql — Where and when were retained observations collected?

Group retained provenance by source/retailer/date. This is after the publisher’s product consolidation, not a complete comparison of retailers.

```sql
-- Retained provenance after the publishers consolidated retailer products.
SELECT source_id, retailer, collection_date, COUNT(*) AS observations,
 COUNT(DISTINCT product_id) AS products FROM active GROUP BY ALL ORDER BY source_id, retailer;
```

- **Line 1:** `-- Retained provenance after the publishers consolidated retailer products.` — Comment explaining the business scope; SQL does not execute it.
- **Line 2:** `SELECT source_id, retailer, collection_date, COUNT(*) AS observations,` — Count retained filtered rows, including ambiguous repeats; other selected fields define this group’s context.
- **Line 3:** `COUNT(DISTINCT product_id) AS products FROM active GROUP BY ALL ORDER BY source_id, retailer;` — Count distinct source-scoped entity IDs (and any other selected measures); repeated observations do not create extra entities.

## brand_product_leaders.sql — Which lines are largest within each sampled brand?

Count each line first, then use DENSE_RANK within source/brand so ties share a rank without gaps. Rows are not collapsed by the window function.

```sql
-- Rank product lines within each source and brand.
WITH sizes AS (
 SELECT source_id, brand_id, brand, product_id, product, COUNT(*) AS shades FROM active GROUP BY ALL
)
SELECT *, DENSE_RANK() OVER (PARTITION BY source_id,brand_id ORDER BY shades DESC) AS brand_rank
FROM sizes ORDER BY source_id,brand,brand_rank;
```

- **Line 1:** `-- Rank product lines within each source and brand.` — Comment explaining the business scope; SQL does not execute it.
- **Line 2:** `WITH sizes AS (` — Begin a named CTE, a temporary result used by the remaining query.
- **Line 3:** `SELECT source_id, brand_id, brand, product_id, product, COUNT(*) AS shades FROM active GROUP BY ALL` — Count retained rows at the current product or brand grouping level.
- **Line 4:** `)` — Close this intermediate result; the next CTE or final SELECT follows.
- **Line 5:** `SELECT *, DENSE_RANK() OVER (PARTITION BY source_id,brand_id ORDER BY shades DESC) AS brand_rank` — Rank counts within each source/brand partition; equal counts receive the same rank.
- **Line 6:** `FROM sizes ORDER BY source_id,brand,brand_rank;` — Sort output for the displayed business ranking; ordering changes presentation, not totals.

## Schema and relationship walkthrough

schema.sql creates dimensions before facts so foreign keys can reference existing keys. sources identifies the sample; brands points to sources; products points to brands; markets records source/market/retailer; shade_observations references all four. A primary key prevents repeated identifiers. `CREATE VIEW observations` joins these tables to attach names and collection year without copying them into facts. The product join includes product-brand agreement. Pipeline LEFT JOIN audits check orphans and mismatched source relationships, and compare joined cardinality with original retained rows. The database loader inserts dimension DataFrames first, then unions the source-specific fact DataFrames with compatible column order.

The view is not a cross-year entity-matching join. Reusing a name never establishes that two products were equivalent samples. The only annotation matching is within 2021 on URL/image, after repeated annotation keys have been combined.
