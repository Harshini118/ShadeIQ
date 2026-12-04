import streamlit as st
import plotly.express as px
from src.visualization import styled, PALETTE


def render(frame, engine):
    k = engine.query("kpis").iloc[0]
    labels = [
        (
            "observations",
            "Shade observations",
            "Retained source rows, including flagged ambiguous repeats.",
        ),
        ("brands", "Brands¹", "Distinct source-scoped brand IDs."),
        ("products", "Product lines¹", "Distinct source-scoped product IDs."),
        (
            "avg_shades",
            "Shades / line",
            "Filtered observations divided by represented product lines.",
        ),
        (
            "category_coverage",
            "Category coverage",
            "Represented bins / five bins. Descriptive, not an inclusivity score.",
        ),
        (
            "balance",
            "Distribution balance",
            "100 × [1 − Σ|bin share − 0.2| / 1.6]. Equal shares = 100; one bin = 0.",
        ),
    ]
    cards = st.columns(3) + st.columns(3)
    for col, (key, label, help_text) in zip(cards, labels):
        value = k[key]
        formatted = (
            "—"
            if __import__("pandas").isna(value)
            else (
                f"{value:,.0f}"
                if key in ["observations", "brands", "products"]
                else f"{value:.1f}"
                + ("%" if key in ["category_coverage", "balance"] else "")
            )
        )
        col.metric(label, formatted, help=help_text)
    st.caption(
        "¹ IDs are distinct within a dataset. Lightness metrics use valid swatches only. Equal-bin balance is a descriptive reference, not an ideal population distribution."
    )
    st.markdown("### Assortment at a glance")
    a, b = st.columns([1.15, 1])
    distribution = engine.query("shade_distribution")
    with a:
        fig = px.bar(
            distribution,
            x="bin",
            y="shades",
            color="bin",
            color_discrete_sequence=PALETTE,
            hover_data=["percent"],
            labels={"bin": "HSL lightness bin", "shades": "Observations"},
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(styled(fig, "Where the digital swatches sit"), width="stretch")
    leaders = engine.query("brand_rankings").head(10).copy()
    leaders["label"] = leaders.brand + " · " + leaders.collection_year.astype(str)
    with b:
        fig = px.bar(
            leaders.sort_values("shades"),
            x="shades",
            y="label",
            orientation="h",
            color_discrete_sequence=[PALETTE[1]],
            hover_data=["product_lines", "average_shades"],
            labels={"label": "", "shades": "Observations"},
        )
        st.plotly_chart(
            styled(fig, "Largest sampled brand assortments"), width="stretch"
        )
    st.markdown("### Evidence into decisions")
    top = leaders.iloc[0]
    peak = distribution.sort_values("shades", ascending=False).iloc[0]
    st.write(
        f"**Descriptive finding.** {top.brand} ({int(top.collection_year)}) has {int(top.shades):,} observations across {int(top.product_lines)} represented lines in this filter. The {peak.bin} bin contains {peak.percent:.1f}% of valid swatches."
    )
    st.write(
        "**Investigation.** Compare individual product spectra before using assortment size as a proxy for breadth. Validate potential gaps against current stock, undertones, wear tests and customer research."
    )
    markets = engine.query("market_comparison")
    if not markets.empty:
        st.markdown("### Historical international sample · May 2018")
        st.caption(
            "US groups 0–4 are selected reference/bestseller/recommended lines; groups 5, 6, 7 map to Nigeria, Japan, India. Unequal, purposive samples."
        )
        st.dataframe(markets, hide_index=True, width="stretch")
        st.plotly_chart(
            styled(
                px.bar(
                    markets,
                    x="market",
                    y="mean_lightness",
                    color_discrete_sequence=[PALETTE[1]],
                    labels={
                        "mean_lightness": "Mean HSL lightness",
                        "market": "Sampled market",
                    },
                ),
                "Digital swatch lightness across sampled assortments",
            ),
            width="stretch",
        )
    with st.expander("Dataset and retailer provenance"):
        st.dataframe(engine.query("source_summary"), hide_index=True)
        st.dataframe(engine.query("retailer_summary"), hide_index=True)
