# Practice exercises

Attempt these before opening SOLUTIONS.md. There are **45 exercises**: 15 SQL, 10 pandas, 5 Streamlit, 5 validation, 5 debugging and 5 business interpretation. Debugging examples are explicitly hypothetical except the documented double-# bug. Use the real datasets unless a toy fixture is specified. Work in a local branch and rerun validation after changes.

For SQL, open the project database with Python:

```python
import duckdb
con=duckdb.connect('data/processed/shadeiq.duckdb',read_only=True)
print(con.execute('SELECT COUNT(*) FROM observations').df())
```

For pandas use src.clean_data.load_raw or src.database.read_observations. SQL solutions query the persistent `observations` view, while production analytical files query the widget-filtered `active` view.

## SQL

1. **SQL-01:** Count observations by source.

2. **SQL-02:** List 2021 brands alphabetically without repeats.

3. **SQL-03:** Count observations by brand within source.

4. **SQL-04:** Find 2021 product lines with more than 20 observations.

5. **SQL-05:** Find observations without valid hexadecimal values.

6. **SQL-06:** Calculate average shades per product by brand and source using a CTE.

7. **SQL-07:** Calculate each lightness bin percentage in the 2021 sample.

8. **SQL-08:** Show count and span for MAC and Morphe 2021 lines.

9. **SQL-09:** Summarize the four 2018 sampled markets.

10. **SQL-10:** Join fact rows to product names using a legitimate key.

11. **SQL-11:** Audit facts for unmatched product keys using a LEFT JOIN.

12. **SQL-12:** Stack the source-specific observation IDs with UNION ALL.

13. **SQL-13:** Rank product sizes within each source and brand.

14. **SQL-14:** Create a CASE expression for 2018 missing HSV hue and count it.

15. **SQL-15:** Independently calculate five-bin balance for 2021 including empty bins.

## pandas

1. **pandas-01:** Load both original observation files without losing label text.

2. **pandas-02:** Show missing values for every 2021 column.

3. **pandas-03:** Inspect 2018 exact repeated raw rows and distinguish excess from members.

4. **pandas-04:** Normalize a whitespace-heavy brand name in a clearly identified toy series.

5. **pandas-05:** Load cleaned observations and count product lines per source.

6. **pandas-06:** Count valid 2021 swatches in every defined lightness bin.

7. **pandas-07:** Calculate the mean 2021 observations per line independently.

8. **pandas-08:** Filter the 2018 India sample to valid HSL values at least 60.

9. **pandas-09:** Combine annotations per URL/image and verify one-to-one cardinality.

10. **pandas-10:** Round-trip an actual SQL comparison export and independently verify totals.

## Streamlit

1. **Streamlit-01:** Add a toggle to hide flagged exact-repeat members without changing the baseline default.

2. **Streamlit-02:** Add a retailer filter that updates all KPIs and charts.

3. **Streamlit-03:** Show an additional histogram with source-specific colors.

4. **Streamlit-04:** Add a download of the visible shade distribution table.

5. **Streamlit-05:** Change swatch display density to include a 1,440 option and verify it.

## Validation

1. **Validation-01:** Write a hand-known test for a two-shade single-bin distribution.

2. **Validation-02:** Test all-missing colors while retaining observation count.

3. **Validation-03:** Reconcile a 2021 single-brand slice independently.

4. **Validation-04:** Prove a duplicate annotation key would multiply an unprotected join.

5. **Validation-05:** Verify a raw-file hash without running the production hash assertion.

## Debugging

1. **Debugging-01:** Toy bug: why does value.lstrip("#") accept ##FFFFFF? Fix it.

2. **Debugging-02:** Toy bug: an average uses N/B instead of N/P. Detect and repair it.

3. **Debugging-03:** Toy bug: an INNER JOIN to observed bins omits zero bins. Repair it.

4. **Debugging-04:** Toy bug: filling missing lightness with zero changes distribution. Repair it.

5. **Debugging-05:** Toy bug: a filter changes cards but not the export. Repair and test it.

## Business interpretation

1. **Business-01:** Explain why 63 versus 60 observations does not establish broader coverage.

2. **Business-02:** Interpret 100% pooled coverage with 50.35% in one bin.

3. **Business-03:** Explain what the 2018 market means can and cannot say.

4. **Business-04:** Recommend the next step for an absent product bin.

5. **Business-05:** Explain why naming percentages across categories can exceed 100%.

## Active recall

Without opening the code: define an observation; list source differences; derive HSL; explain all six KPIs and 1.6; draw PK/FK relationships; distinguish INNER/LEFT/UNION ALL; identify why joins multiply rows; explain missing lightness; demonstrate a filter; name one actual bug; describe one verified finding and its limitation; explain what AI generated versus what you personally verified.

## Three-day learning schedule

**Day 1 — sources and SQL (about 3 hours).** Read DATA_SOURCES and DATA_DICTIONARY. Verify raw counts manually in Python. Complete SQL 1–10 and pandas 1–6. Explain why two samples are not a trend. Recreate the five-shade expected values on paper.

**Day 2 — calculations and verification (about 3 hours).** Trace kpis.sql and product_comparison.sql using SQL_GUIDE. Complete SQL 11–15, pandas 7–10 and validation 1–5. Run pytest, read the reconciliation CSV and intentionally reproduce the double-# bug on a temporary branch. Explain every denominator aloud.

**Day 3 — demonstration and ownership (about 3 hours).** Complete the five UI changes, five debugging tasks and five business tasks. Review solutions only after attempts. Restore or commit intended changes, rerun checks, practice the 30/90-second and five-minute walkthroughs, and record your own review evidence in AI_DEVELOPMENT_LOG. Ask a peer to challenge the market and inclusivity interpretations.

## Three priorities before listing this on a résumé

1. Recalculate the six KPIs on the hand-known fixture and one real product, using your own SQL and pandas code; explain balance without notes.
2. Trace and reproduce the annotation key issue: bad join 6,818 versus correct 6,816 rows. Add a test you wrote yourself for an independently varied brand/product denominator.
3. Make and test one visible Streamlit change (retailer filter is a good choice), then deliver the five-minute demo and explain source comparability without reading the guide.
