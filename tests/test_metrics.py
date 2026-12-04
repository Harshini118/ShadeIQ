import io
import pandas as pd
import pytest
from src.database import Analytics
from src.metrics import pandas_kpis, filter_data, comparison_csv


def test_manual_six_kpis(engine):
    result = engine.query("kpis").iloc[0]
    assert result.observations == 5
    assert result.brands == 2
    assert result.products == 2
    assert result.avg_shades == 2.5
    assert result.category_coverage == 100
    assert result.balance == pytest.approx(100)


def test_manual_bin_percentages(engine):
    result = engine.query("shade_distribution")
    assert result.shades.tolist() == [1, 1, 1, 1, 1]
    assert result.percent.tolist() == [20] * 5
    assert result.percent.sum() == 100


def test_single_product_known_metrics(five_shades):
    subset = filter_data(five_shades, products=[five_shades.product_id.iloc[0]])
    e = Analytics(subset)
    r = e.query("kpis").iloc[0]
    e.close()
    assert r.observations == 2 and r.brands == 1 and r.products == 1
    assert r.avg_shades == 2 and r.category_coverage == 40
    assert r.balance == pytest.approx(25)


def test_single_brand_filter(five_shades):
    out = filter_data(five_shades, brands=[five_shades.brand_id.iloc[-1]])
    assert len(out) == 3 and out.brand.unique().tolist() == ["B"]


def test_empty_no_division_by_zero(five_shades):
    e = Analytics(five_shades.iloc[:0])
    r = e.query("kpis").iloc[0]
    e.close()
    assert r.observations == 0 and r.products == 0
    assert pd.isna(r.avg_shades) and pd.isna(r.balance) and pd.isna(r.category_coverage)


def test_all_missing_colors_undefined(five_shades):
    f = five_shades.copy()
    f["hsl_lightness"] = float("nan")
    f["hex"] = None
    f["lightness_bin"] = None
    e = Analytics(f)
    r = e.query("kpis").iloc[0]
    e.close()
    assert r.observations == 5 and pd.isna(r.balance) and pd.isna(r.category_coverage)


def test_one_bin_balance_zero(five_shades):
    e = Analytics(five_shades.iloc[:1])
    r = e.query("kpis").iloc[0]
    e.close()
    assert r.balance == 0 and r.category_coverage == 20


def test_filtered_total(five_shades):
    out = filter_data(five_shades, bounds=(20, 60), include_missing=False)
    assert len(out) == 3


def test_empty_source_selection(five_shades):
    assert filter_data(five_shades, sources=[]).empty


def test_missing_filter_behavior(five_shades):
    f = five_shades.copy()
    f.loc[0, "hsl_lightness"] = float("nan")
    assert len(filter_data(f, bounds=(20, 60), include_missing=True)) == 4
    assert len(filter_data(f, bounds=(20, 60), include_missing=False)) == 3


def test_comparison_export_known_values(engine):
    export = pd.read_csv(io.BytesIO(comparison_csv(engine.query("product_comparison"))))
    assert export.shades.sum() == 5
    a = export[export.brand.eq("A")].iloc[0]
    b = export[export.brand.eq("B")].iloc[0]
    assert a.shades == 2 and a.lightness_span == 20 and a.balance == pytest.approx(25)
    assert b.shades == 3 and b.lightness_span == 60 and b.category_coverage == 60


def test_export_escapes_formulas():
    result = comparison_csv(pd.DataFrame(dict(brand=["=SUM(A1)"])))
    assert "'=SUM(A1)" in result.decode()


def test_sparse_bin_denominators(engine):
    rows = engine.query("sparse_bins")
    a = rows[rows.brand.eq("A")]
    assert a.valid.unique().tolist() == [2]
    assert a.shades.sum() == 2
    assert a.share.sum() == 1
    assert len(a[a.status.eq("Absent")]) == 3


def test_sql_pandas_manual_agreement(five_shades, engine):
    sql = engine.query("kpis").iloc[0]
    for key, value in pandas_kpis(five_shades).items():
        assert sql[key] == pytest.approx(value)


def test_average_denominator_is_products_not_brands(five_shades):
    f = five_shades.copy()
    f.loc[4, "product_id"] = "third_product"
    f.loc[4, "product"] = "Three"
    e = Analytics(f)
    result = e.query("kpis").iloc[0]
    e.close()
    assert result.brands == 2 and result.products == 3
    assert result.avg_shades == pytest.approx(5 / 3)


def test_naming_heatmap_missing_denominator_is_blank():
    from src.visualization import naming_matrix
    from src.config import BINS

    rows = pd.DataFrame(
        {
            "category": ["food", "color", "color"],
            "lightness_bin": [BINS[0], BINS[0], BINS[1]],
            "percent_within_bin": [50.0, 50.0, 100.0],
        }
    )
    matrix = naming_matrix(rows)
    assert matrix.loc["food", BINS[1]] == 0
    assert pd.isna(matrix.loc["food", BINS[2]])
    assert matrix.loc["color", BINS[1]] == 100
