"""Streamlit's official simulated runtime exercises actual widgets and pages."""

from pathlib import Path
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def app():
    return AppTest.from_file(APP, default_timeout=30).run()


def test_default_page_kpis():
    a = app()
    assert not a.exception
    assert a.metric[0].value == "6,816"
    assert a.metric[1].value == "107"
    assert a.metric[2].value == "328"


def test_all_four_pages_render():
    a = app()
    for page in [
        "Shade Spectrum Analytics",
        "Competitive Intelligence",
        "Data Quality & Methodology",
        "Market Overview",
    ]:
        a.radio(key="page").set_value(page).run()
        assert not a.exception


def test_dataset_filter_reset_and_empty():
    a = app()
    a.multiselect(key="sources").set_value(["pudding_2018"]).run()
    assert not a.exception and a.metric[0].value == "625"
    a.multiselect(key="sources").set_value([]).run()
    assert not a.exception and len(a.info) > 0
    a.button[0].click().run()
    assert not a.exception and a.metric[0].value == "6,816"


def test_dependent_filters_and_lightness():
    a = app()
    from src.database import read_observations

    f = read_observations()
    brand = f[f.collection_year.eq(2021)].brand_id.iloc[0]
    a.multiselect(key="brands").set_value([brand]).run()
    assert not a.exception and a.metric[1].value == "1"
    a.slider(key="lightness").set_value((0, 0)).run()
    assert not a.exception and len(a.info) > 0
