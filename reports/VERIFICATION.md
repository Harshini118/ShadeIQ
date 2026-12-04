# Verification record

Local session: December 3, 2026, America/Los_Angeles.

- Raw pinned files downloaded and hashes checked; all original source rows retained.
- Pipeline rebuilt successfully: 7,441 observations, zero invalid hex, zero exclusions, zero orphan/mismatched keys, unchanged fact join cardinality.
- Independent reconciliation: 4,696 checks passed; zero failures. Expected/actual/scope are recorded per check.
- pytest: 57 cases passed, zero failures/errors/skips. Actual stdout, XML and JSON summaries are included.
- Streamlit AppTest exercised all four pages plus source, brand, lightness, empty/reset behavior.
- Local server health endpoint returned HTTP 200 and ok. Actual rendered overview, spectrum, competitive and quality pages inspected in the browser; screenshots are genuine app captures.
- All 15 SQL exercise solution queries were executed against the real DuckDB without errors.
- Guide contains 45 interview questions/answers and 45 exercise prompts.

Limits: no student manual review or exercise completion is asserted; remote GitHub CI, cloud deployment, broader accessibility and cross-browser checks have not been performed. Stored report timestamps are UTC. Re-run pipeline and verify after code/data changes.
