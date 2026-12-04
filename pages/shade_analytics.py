import streamlit as st
import plotly.express as px
from src.visualization import styled, swatch_grid, naming_matrix, PALETTE
from src.config import BINS


def render(frame, engine):
    st.markdown("### The digital shade library")
    limit = st.select_slider("Swatches shown", [120, 240, 480, 960], value=240)
    st.caption(
        f"Showing {min(limit,int(frame.hex.notna().sum())):,} evenly spaced observations from the sorted digital spectrum, dark to light. Charts below use all filtered rows. Hover for actual source information."
    )
    st.plotly_chart(swatch_grid(frame, limit), width="stretch")
    a, b = st.columns(2)
    with a:
        st.plotly_chart(
            styled(
                px.histogram(
                    frame,
                    x="hsl_lightness",
                    nbins=25,
                    color_discrete_sequence=[PALETTE[1]],
                    labels={"hsl_lightness": "HSL lightness (0–100)"},
                ),
                "Digital lightness distribution",
            ),
            width="stretch",
        )
    with b:
        d = engine.query("shade_distribution")
        st.plotly_chart(
            styled(
                px.bar(
                    d,
                    x="bin",
                    y="percent",
                    color_discrete_sequence=[PALETTE[2]],
                    hover_data=["shades"],
                    labels={"bin": "HSL bin", "percent": "% of valid swatches"},
                ),
                "Coverage across five transparent bins",
            ),
            width="stretch",
        )
    st.markdown("### Inspect a product spectrum")
    products = engine.query("product_comparison")
    lookup = (
        products.set_index("product_id")
        .apply(
            lambda r: f"{r['brand']} · {r['product']} · {r['collection_year']} · {r['market']}",
            axis=1,
        )
        .to_dict()
    )
    selected = st.multiselect(
        "Product spectra (up to 8)",
        list(lookup),
        default=list(lookup)[:3],
        format_func=lookup.get,
        max_selections=8,
    )
    if selected:
        detail = frame[frame.product_id.isin(selected)].copy()
        detail["line"] = detail.product_id.map(lookup)
        fig = px.scatter(
            detail,
            x="hsl_lightness",
            y="line",
            hover_name="shade_label",
            hover_data=["brand", "hex", "market", "source_id"],
            labels={"hsl_lightness": "HSL lightness (0–100)", "line": ""},
        )
        fig.update_traces(
            marker=dict(
                color=detail.hex.fillna("#999999"),
                size=12,
                line=dict(width=1, color="#795146"),
            )
        )
        fig.update_xaxes(range=[0, 100])
        st.plotly_chart(styled(fig, height=280 + len(selected) * 25), width="stretch")
    else:
        st.info("Choose a line to inspect its actual swatches.")
    naming = engine.query("naming_patterns")
    if not naming.empty:
        st.markdown("### Naming language · 2021 annotations")
        matrix = naming_matrix(naming)
        st.plotly_chart(
            styled(
                px.imshow(
                    matrix,
                    color_continuous_scale=["#F1EBE3", "#795146"],
                    labels=dict(color="% in bin", x="HSL bin", y="Naming category"),
                    aspect="auto",
                ),
                height=510,
            ),
            width="stretch",
        )
        st.caption(
            "Each cell is annotated shades in a category / all annotated shades within that bin. Blank bins have no annotated denominator. Publisher-assigned categories overlap. No causal inference; unannotated shades are excluded from these denominators."
        )
