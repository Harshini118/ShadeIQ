import duckdb
import pandas as pd
from src.config import DB, SQL
from src.database import read_observations, build_database, Analytics
from src.validation import reconcile


def test_fixture_reconciliation(five_shades):
    assert reconcile(five_shades).passed.all()


def test_relational_join_integrity(five_shades, tmp_path):
    path = tmp_path / "test.duckdb"
    build_database(five_shades, path)
    with duckdb.connect(str(path)) as con:
        assert con.execute("SELECT COUNT(*) FROM observations").fetchone()[0] == 5
        assert (
            con.execute(
                "SELECT COUNT(DISTINCT observation_id) FROM observations"
            ).fetchone()[0]
            == 5
        )
        assert con.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 2
        assert (
            con.execute(
                "SELECT COUNT(*) FROM shade_observations s LEFT JOIN products p USING(product_id) WHERE p.product_id IS NULL"
            ).fetchone()[0]
            == 0
        )


def test_actual_source_counts():
    frame = read_observations()
    counts = frame.groupby("source_id").size().to_dict()
    assert counts == {"pudding_2018": 625, "pudding_2021": 6816}
    assert frame.groupby("source_id").brand_id.nunique().to_dict() == {
        "pudding_2018": 36,
        "pudding_2021": 107,
    }
    assert frame.groupby("source_id").product_id.nunique().to_dict() == {
        "pudding_2018": 39,
        "pudding_2021": 328,
    }


def test_actual_join_and_annotation_cardinality():
    f = read_observations()
    assert len(f) == 7441 and f.observation_id.is_unique
    assert f.categories.notna().sum() == 5305
    assert f[f.collection_year.eq(2018)].exact_repeat_flag.sum() == 8


def test_all_analytical_sql_runs_on_empty():
    f = read_observations().iloc[:0]
    e = Analytics(f)
    for file in SQL.glob("*.sql"):
        if file.stem != "schema":
            assert isinstance(e.query(file.stem), pd.DataFrame)
    e.close()


def test_real_reconciliation_report_passes():
    from src.config import REPORTS

    report = pd.read_csv(REPORTS / "reconciliation.csv")
    assert len(report) > 100 and report.passed.all()
