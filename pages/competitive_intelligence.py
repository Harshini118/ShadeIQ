import streamlit as st
import plotly.express as px
from src.visualization import styled, PALETTE
from src.metrics import comparison_csv


def render(frame, engine):
    st.markdown("### Size is one part of the story")
    comparison = engine.query("product_comparison")
    lookup = (
        comparison.set_index("product_id")
        .apply(
            lambda r: f"{r['brand']} · {r['product']} · {r['collection_year']} · {r['market']}",
            axis=1,
        )
        .to_dict()
    )
    brand_lookup = (
        comparison.drop_duplicates("brand_id")
        .set_index("brand_id")
        .apply(lambda r: f"{r['brand']} · {r['collection_year']}", axis=1)
        .to_dict()
    )
    # Comparison choices apply to this panel; global filters still bound the population.
    chosen_brands = st.multiselect(
        "Compare brands (optional)", list(brand_lookup), format_func=brand_lookup.get
    )
    candidates = (
        comparison[comparison.brand_id.isin(chosen_brands)]
        if chosen_brands
        else comparison
    )
    ids = candidates.product_id.tolist()
    selected = st.multiselect(
        "Compare product lines",
        ids,
        default=ids[:3],
        format_func=lookup.get,
        max_selections=8,
    )
    st.caption(
        "The scatterplot includes all globally filtered lines; selections below control the comparison table, bars, sparse-bin inspection and export."
    )
    plot = comparison.copy()
    plot["dataset"] = plot.collection_year.astype(str)
    fig = px.scatter(
        plot,
        x="shades",
        y="lightness_span",
        size="valid_swatches",
        color="dataset",
        hover_name="product",
        hover_data=["brand", "market", "category_coverage", "balance"],
        labels={
            "shades": "Shade observations",
            "lightness_span": "HSL lightness span (max − min)",
        },
        color_discrete_sequence=PALETTE,
    )
    st.plotly_chart(
        styled(fig, "Assortment size versus digital breadth"), width="stretch"
    )
    if selected:
        picked = comparison[comparison.product_id.isin(selected)].copy()
        picked["line"] = (
            picked.brand
            + " · "
            + picked["product"].map(lambda x: x[:16] + "…" if len(x) > 16 else x)
        )
        a, b = st.columns(2)
        for column, measure, title, color in [
            (a, "shades", "Range size", PALETTE[1]),
            (b, "lightness_span", "Digital breadth", PALETTE[2]),
        ]:
            fig = px.bar(
                picked,
                x=measure,
                y="product_id",
                orientation="h",
                hover_name="product",
                hover_data=["brand", "collection_year", "market"],
                color_discrete_sequence=[color],
                labels={
                    "product_id": "",
                    measure: (
                        "Observations" if measure == "shades" else "HSL lightness span"
                    ),
                },
            )
            # IDs keep lines distinct even when abbreviated display labels coincide.
            fig.update_yaxes(
                tickmode="array",
                tickvals=picked.product_id.tolist(),
                ticktext=picked.line.tolist(),
            )
            with column:
                st.plotly_chart(styled(fig, title), width="stretch")
        st.dataframe(
            picked[
                [
                    "brand",
                    "product",
                    "collection_year",
                    "market",
                    "shades",
                    "valid_swatches",
                    "minimum_lightness",
                    "maximum_lightness",
                    "lightness_span",
                    "category_coverage",
                    "balance",
                ]
            ],
            hide_index=True,
            width="stretch",
        )
        st.download_button(
            "Download comparison report",
            comparison_csv(picked.drop(columns="line")),
            "shadeiq_comparison.csv",
            "text/csv",
        )
        sparse = engine.query("sparse_bins")
        sparse = sparse[sparse.product_id.isin(selected)]
        st.markdown("### Portions to investigate")
        st.caption(
            "Absent = no valid swatches in the bin; sparse = less than 10% of that line’s valid swatches. The threshold is an editable investigation heuristic, not evidence of unmet demand. Lightness filters can create apparent gaps."
        )
        st.dataframe(
            sparse[sparse.status.ne("Present")][
                [
                    "brand",
                    "product",
                    "market",
                    "bin",
                    "shades",
                    "valid",
                    "share",
                    "status",
                ]
            ],
            hide_index=True,
            width="stretch",
        )
    else:
        st.info("Choose product lines to create a downloadable comparison.")
    with st.expander("Comparatively narrow lines · at least five valid swatches"):
        st.dataframe(
            engine.query("narrow_products").drop(columns="product_id"),
            hide_index=True,
            width="stretch",
        )
    with st.expander("Largest lines within each brand"):
        st.dataframe(
            engine.query("brand_product_leaders").drop(
                columns=["brand_id", "product_id"]
            ),
            hide_index=True,
            width="stretch",
        )
