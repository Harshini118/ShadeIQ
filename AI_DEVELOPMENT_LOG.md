# AI-assisted development and verification log

Session date: **December 3, 2026 (America/Los_Angeles)**. This is a factual record of the Codex session, not a claim that the student independently wrote, debugged or reviewed the code. Machine report timestamps are UTC and may fall on December 4 while the local session is December 3.

## Attribution of work

**AI-generated:** source inspection/download code, pandas cleaning and profiling, schema/SQL, metrics, filters, Streamlit pages, Plotly charts, reconciliation, pytest fixtures/tests, CI configuration and documentation. AI assistance was also used to interpret published metadata and inspect the local running browser.

**Actually automated/observed:** immutable raw downloads and hash recording; actual CSV structure inspection; DuckDB build; pandas/SQL comparisons; pytest and Streamlit AppTest runs; local server launch; browser inspection and screenshots of real rendered pages. Black formatted Python for readability; it is a development tool, not an app dependency. Browser screenshot evidence complements the simulated widget tests.

**Not performed by the student in this session:** manual code review, independent hand calculations, exercises, interview practice, stakeholder interviews, product testing, GitHub publishing, remote CI or cloud deployment. No customer adoption or commercial impact is claimed.

## Decisions and source observations

- Pin the upstream data repository commit and retain raw originals, READMEs and MIT notice; no fresh retailer scraping.
- Use source-scoped brand and product IDs; do not assume cross-year names identify equivalent products. Common facts are combined with SQL UNION ALL.
- Keep one observation per source row, even the four ambiguous exact excess 2018 rows. No shade ID/name exists in that file; equal hex does not prove duplicate shade identity.
- Preserve original 2018 Lab L and 2021 HSL values, but recompute common HSL from every valid hex. The 2018 README's 0–1 description differs from the file's observed 11–95 values; document the discrepancy.
- Verify the 2021 naming file rather than treating its stated 5,307 rows as unique shades. Two repeated URL/image keys yield 5,305 unique swatches. Combine categories before a validated one-to-one join. Do not count annotation records as additional observations.
- Use five equal-width digital lightness bins and an explicit normalized L1 balance measure. These choices do not validate skin-tone categories or inclusivity.
- Keep SQL calculations simple and central. A persistent local database supplies joined observations; an in-memory registered filtered view powers runtime SQL.

## Actual development errors and corrections

1. **Working-directory invocation error:** one file-generation command ran relative to the project subdirectory while its paths assumed the workspace root. The command reported missing paths and did not create the intended files. It was rerun from the correct workspace; subsequent pipeline execution succeeded. This was an execution error, not a dataset issue.
2. **First pytest run: 54 passed, 1 failed.** The invalid-hex case `##FFFFFF` was accepted because `lstrip('#')` removed every leading #. Changed to `removeprefix('#')`, then reran tests successfully. The regression test remains.
3. **Browser layout defect:** six cards in a single row truncated labels/values at the inspected width. Changed the overview to two rows of three and reinforced editorial heading styles. Quality-page card values were shortened while full counts remain in source tables/captions.
4. **Readability refinements:** the swatch grid initially showed only the darkest first rows; it now explicitly displays evenly spaced observations from the full filtered spectrum. Competitive table columns prioritize business fields, with technical IDs retained in exports. Bar positions use product IDs while labels are shortened so similar display prefixes cannot collapse separate products.
5. **Browser automation behavior:** a semantic radio check did not change state; a direct accessibility click succeeded. This was an automation interaction limitation, not evidence of an app calculation failure.

The repeated annotation keys and inconsistent lightness metadata were discovered during source inspection and handled before they could inflate production totals. They are source issues, not invented application bugs.

An additional code review found that the naming heatmap filled bins with no annotated denominator as 0%. Those bins now stay blank; a hand-known regression case distinguishes undefined bins from true zero category memberships.

## Final verification evidence

57 pytest cases passed, zero failures/errors/skips. 4,696 reconciliation checks passed. Review reports/test_results.json, pytest_output.txt, pytest.xml, reconciliation.csv and data_profile.json. Tests include a five-observation, two-brand, two-product fixture with independently known expected values. An additional case varies products independently of brands to guard the average denominator. Exported product values are compared with independent group calculations. Raw count audits and FK/cardinality checks complement aggregate agreement.

The actual browser comparison download was also saved and verified: three product lines totaling 183 observations, with counts/spans/coverage/balance independently checked. Evidence: reports/browser_export_verification.json and browser_comparison.csv.

Only local Python 3.12 execution and the inspected browser are verified. GitHub Actions/Streamlit Community Cloud configurations are provided but have not been executed remotely. Tests can still share conceptual assumptions; equal digital-bin balance is not a proven business objective. Screenshot files reflect the displayed filters at capture, not all possible interactions or devices.

## Manual review still required [STUDENT]

Read and explain clean_data.py, schema.sql, kpis.sql, product_comparison.sql, validation.py and the filter block in app.py. Recompute expected values on paper. Inspect all cells of one product export against source rows. Review market mapping, ambiguous duplicate policy, normalization and annotation denominators. Review requirements pins, source attribution, CI and deployment instructions before publishing. Compare chart behavior under no-match, single-product, combined-source and missing-color test scenarios. Record your actual review date and work below; do not mark these tasks complete merely because the code exists.

## Ownership exercises

Follow the three prioritized tasks in PRACTICE_EXERCISES.md: independently calculate KPIs, reproduce/protect annotation join cardinality, and implement/test a retailer filter. Then practice the five-minute explanation and answer questions without AI. Only then personalize the supplied interview scripts and résumé claims to accurately describe your own contribution.

## Student follow-up entries

No student follow-up work recorded yet. Add: date, file/query reviewed, hand-known expectation, command run, actual result, discrepancy and correction, and what you can now explain independently.
