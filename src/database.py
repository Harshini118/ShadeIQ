"""Build the small star schema and execute SQL files with a filtered active view."""

import duckdb
import pandas as pd
from src.config import DB, SQL, SOURCE_LABELS

FACT_COLUMNS = "observation_id source_id source_row brand_id product_id market_id collection_date shade_name shade_specific shade_label hex hsl_lightness lightness_bin source_lightness source_lightness_model source_group source_brand_code source_product_code url img_src exact_repeat_flag candidate_repeat_flag categories original_json".split()


def build_database(frame, path=DB):
    path.parent.mkdir(parents=True, exist_ok=True)
    # Only replace this project's generated database, never a user-selected database.
    if path.exists():
        path.unlink()
    con = duckdb.connect(str(path))
    con.execute((SQL / "schema.sql").read_text())
    for source_id in frame.source_id.unique():
        year = int(frame.loc[frame.source_id.eq(source_id), "collection_year"].iloc[0])
        slug = "2018/06/makeup-shades/" if year == 2018 else "2021/03/foundation-names/"
        con.execute(
            "INSERT INTO sources VALUES (?, ?, ?, ?)",
            [
                source_id,
                year,
                SOURCE_LABELS.get(source_id, source_id),
                "https://pudding.cool/" + slug,
            ],
        )
    for table, columns in [
        ("brands", ["brand_id", "source_id", "brand"]),
        ("products", ["product_id", "brand_id", "product"]),
        ("markets", ["market_id", "source_id", "market", "retailer"]),
    ]:
        dim = frame[columns].drop_duplicates()
        con.register("dimension_input", dim)
        con.execute(f"INSERT INTO {table} SELECT * FROM dimension_input")
        con.unregister("dimension_input")
    # Compatible columns only, preserve both samples with UNION ALL. No cross-source match.
    first = frame[frame.source_id.eq("pudding_2018")][FACT_COLUMNS]
    second = frame[~frame.source_id.eq("pudding_2018")][FACT_COLUMNS]
    con.register("input_2018", first)
    con.register("input_2021", second)
    con.execute(
        "INSERT INTO shade_observations SELECT * FROM input_2018 UNION ALL SELECT * FROM input_2021"
    )
    con.close()


def read_observations():
    with duckdb.connect(str(DB), read_only=True) as con:
        return con.execute(
            "SELECT * FROM observations ORDER BY source_id, source_row"
        ).df()


class Analytics:
    def __init__(self, frame):
        self.con = duckdb.connect()
        self.con.register("filtered_frame", frame)
        self.con.execute("CREATE VIEW active AS SELECT * FROM filtered_frame")

    def query(self, name):
        return self.con.execute((SQL / f"{name}.sql").read_text()).df()

    def close(self):
        self.con.close()
