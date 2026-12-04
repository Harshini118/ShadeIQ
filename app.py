"""ShadeIQ entrypoint: streamlit run app.py. SQL powers all aggregated views."""

import html
import pandas as pd
import streamlit as st
from src.config import DB, SOURCE_LABELS
from src.database import read_observations, Analytics
from src.metrics import filter_data, comparison_csv
from pages import (
    market_overview,
    shade_analytics,
    competitive_intelligence,
    data_quality,
)

st.set_page_config(
    page_title="ShadeIQ · Assortment Intelligence", page_icon="◐", layout="wide"
)
st.markdown(
    """<style>
.block-container {max-width:1450px;padding-top:2.5rem;padding-bottom:3rem;}
h1,h2,h3 {font-family:Georgia,serif !important;font-weight:400 !important;letter-spacing:-.035em;}
h1 {font-size:3.5rem !important;} h2 {font-size:2rem !important;}
[data-testid="stMetric"] {background:#F1EBE3;border:1px solid #DED3C7;border-radius:8px;padding:18px 16px;}
[data-testid="stMetricValue"] {font-family:Georgia,serif;font-size:2rem;}
[data-testid="stSidebar"] {border-right:1px solid #DED3C7;}
.kicker {color:#795146;letter-spacing:.15em;font-size:.8rem;font-weight:600;margin-bottom:.5rem;}
.hero-note {font-size:1.1rem;color:#61554D;max-width:790px;line-height:1.7;}
</style>""",
    unsafe_allow_html=True,
)


@st.cache_data
def load_data(mtime):
    return read_observations()


if not DB.exists():
    st.error("Build the local dataset first: python -m src.pipeline")
    st.stop()
all_data = load_data(DB.stat().st_mtime_ns)


def reset():
    for key in [
        "sources",
        "brands",
        "products",
        "markets",
        "lightness",
        "missing",
        "compare_brands",
        "compare_products",
    ]:
        st.session_state.pop(key, None)


def select_many(label, options, key, formatter):
    # Remove stale dependent selections before constructing the widget.
    if key in st.session_state:
        st.session_state[key] = [v for v in st.session_state[key] if v in options]
    return st.sidebar.multiselect(label, options, key=key, format_func=formatter)


with st.sidebar:
    st.markdown("## ShadeIQ")
    st.caption("GLOBAL BEAUTY INTELLIGENCE")
    page = st.radio(
        "Workspace",
        [
            "Market Overview",
            "Shade Spectrum Analytics",
            "Competitive Intelligence",
            "Data Quality & Methodology",
        ],
        key="page",
    )
    st.divider()
    st.button("Reset filters", on_click=reset, width="stretch")
    sources = st.multiselect(
        "Dataset",
        list(SOURCE_LABELS),
        default=["pudding_2021"],
        format_func=SOURCE_LABELS.get,
        key="sources",
    )
base = all_data[all_data.source_id.isin(sources)]
brand_labels = (
    base.drop_duplicates("brand_id")
    .set_index("brand_id")
    .apply(lambda r: f"{r['brand']} · {r['collection_year']}", axis=1)
    .to_dict()
)
brands = select_many("Brand", list(brand_labels), "brands", brand_labels.get)
if brands:
    base = base[base.brand_id.isin(brands)]
markets = select_many("Sampled market", sorted(base.market.unique()), "markets", str)
if markets:
    base = base[base.market.isin(markets)]
product_labels = (
    base.drop_duplicates("product_id")
    .set_index("product_id")
    .apply(
        lambda r: f"{r['brand']} · {r['product']} · {r['market']} · {r['collection_year']}",
        axis=1,
    )
    .to_dict()
)
products = select_many(
    "Product line", list(product_labels), "products", product_labels.get
)
bounds = st.sidebar.slider("HSL lightness", 0, 100, (0, 100), key="lightness")
missing = st.sidebar.checkbox("Include unavailable swatches", value=True, key="missing")
st.sidebar.caption(
    "Empty brand/product/market selection means all available. Empty dataset selection means no data."
)
filtered = filter_data(
    all_data,
    sources=sources,
    brands=brands or None,
    products=products or None,
    markets=markets or None,
    bounds=bounds,
    include_missing=missing,
)
st.markdown(
    '<div class="kicker">SHADEIQ / GLOBAL BEAUTY MARKET & ASSORTMENT INTELLIGENCE</div>',
    unsafe_allow_html=True,
)
st.title(page)
st.markdown(
    '<p class="hero-note">A considered view of assortment size, digital shade breadth and the questions worth investigating next.</p>',
    unsafe_allow_html=True,
)
context = " · ".join(SOURCE_LABELS[s] for s in sources) or "No dataset selected"
st.caption(
    f"{context} | {len(filtered):,} filtered observations | Historical samples; not current inventory"
)
if len(sources) > 1:
    st.info(
        "Combined view pools observations from unlike samples. Brand and product counts are source-scoped; this view does not measure growth or unique global entities."
    )
engine = Analytics(filtered)
try:
    if filtered.empty and page != "Data Quality & Methodology":
        st.info(
            "No observations match these filters. Expand the lightness range, choose a dataset, or reset filters."
        )
    else:
        {
            "Market Overview": market_overview.render,
            "Shade Spectrum Analytics": shade_analytics.render,
            "Competitive Intelligence": competitive_intelligence.render,
            "Data Quality & Methodology": data_quality.render,
        }[page](filtered, engine)
    st.divider()
    st.download_button(
        "Download filtered observations",
        comparison_csv(filtered.drop(columns="original_json")),
        "shadeiq_filtered_observations.csv",
        "text/csv",
    )
    st.caption(
        "Digital swatches reflect website colors, not measured skin tones, wear performance, undertones or customer demand. Data: The Pudding · 2018 and 2021."
    )
finally:
    engine.close()
