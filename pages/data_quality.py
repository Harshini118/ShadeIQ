import json
import pandas as pd
import streamlit as st
from src.config import REPORTS, ROOT


def render(frame, engine):
    profile = json.loads((REPORTS / "data_profile.json").read_text())
    summary = json.loads((REPORTS / "reconciliation_summary.json").read_text())
    a, b, c = st.columns(3)
    a.metric(
        "Retained rows",
        f"{profile['clean_rows']:,}",
    )
    b.metric("Checks passed", f"{summary['passed']:,}")
    c.metric(
        "Invalid hex / exclusions",
        f"{profile['invalid_nonmissing_hex']} / {profile['excluded_rows']}",
    )
    st.caption(
        "All 7,441 original observation rows were retained. File profile, reconciliation and test artifacts describe the full pipeline build. The next table follows current filters. Re-run the pipeline and pytest after edits."
    )
    st.markdown("### Quality within the current filter")
    st.dataframe(engine.query("data_quality"), hide_index=True, width="stretch")
    st.markdown("### Source audit · before cleaning")
    rows = []
    for name, p in profile["raw_profiles"].items():
        rows.append(
            dict(
                source=name,
                rows=p["rows"],
                columns=p["columns"],
                brands=p["unique_brands"],
                brand_products=p["brand_product_pairs"],
                exact_duplicate_excess=p["exact_duplicate_excess"],
            )
        )
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.write(
        f"**Join integrity:** {profile['join_input_rows']:,} input rows → {profile['join_output_rows']:,} joined rows; {profile['orphan_or_mismatched_foreign_keys']} orphan or mismatched foreign keys. The naming file’s {profile['annotation_rows']:,} rows map to {profile['annotation_unique_swatch_keys']:,} swatch keys; repeated annotations were combined before joining."
    )
    st.write(
        "**Duplicate policy:** four ambiguous excess rows (eight members) in 2018 are retained. Without shade identifiers, identical colors cannot establish duplicate shade identity. Zero observation exclusions."
    )
    with st.expander("Column types, missingness, brands and products"):
        st.json(profile)
    st.markdown("### Verification evidence")
    tests = REPORTS / "test_results.json"
    if tests.exists():
        st.json(json.loads(tests.read_text()))
    else:
        st.info(
            "Test evidence has not been generated. Run the documented pytest command."
        )
    reconciliation = pd.read_csv(REPORTS / "reconciliation.csv")
    st.dataframe(reconciliation, hide_index=True, width="stretch")
    st.download_button(
        "Download reconciliation",
        reconciliation.to_csv(index=False),
        "shadeiq_reconciliation.csv",
        "text/csv",
    )
    st.markdown("### Definitions, provenance and limits")
    for title, file in [
        ("Six KPI definitions", "KPI_DEFINITIONS.md"),
        ("Sampling and source attribution", "DATA_SOURCES.md"),
        ("Data dictionary", "DATA_DICTIONARY.md"),
    ]:
        with st.expander(title):
            path = ROOT / file
            if path.exists():
                st.markdown(path.read_text())
            else:
                st.info("Documentation is being prepared.")
