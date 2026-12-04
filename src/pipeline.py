"""Rebuild raw profile, cleaned data, database and reconciled analytical reports."""

import argparse
import json
import hashlib
import duckdb
import pandas as pd
from src.config import RAW, PROCESSED, REPORTS, DB
from src.download_data import download
from src.clean_data import load_raw, clean, add_categories, profile
from src.database import build_database, read_observations, Analytics
from src.validation import write_reconciliation


def run(refresh=False):
    for path in [RAW, PROCESSED, REPORTS]:
        path.mkdir(parents=True, exist_ok=True)
    if refresh or not (RAW / "manifest.json").exists():
        download()
    for record in json.loads((RAW / "manifest.json").read_text()):
        assert (
            hashlib.sha256((RAW / record["file"]).read_bytes()).hexdigest()
            == record["sha256"]
        ), record["file"]
    a, b, c = (
        load_raw("2018_shades.csv"),
        load_raw("allShades.csv"),
        load_raw("allCategories.csv"),
    )
    profiles = {
        name: profile(df)
        for name, df in [("2018", a), ("2021", b), ("2021_annotations", c)]
    }
    for name, filename in [
        ("2018", "2018_shades.csv"),
        ("2021", "allShades.csv"),
        ("2021_annotations", "allCategories.csv"),
    ]:
        inferred = pd.read_csv(RAW / filename)
        profiles[name]["inferred_dtypes"] = {
            col: str(inferred[col].dtype) for col in inferred
        }
    first = clean(a, "pudding_2018")
    second = add_categories(clean(b, "pudding_2021"), c)
    combined = pd.concat([first, second], ignore_index=True)
    combined.to_csv(PROCESSED / "shade_observations.csv", index=False)
    build_database(combined)
    loaded = read_observations()
    assert len(loaded) == len(combined) and loaded.observation_id.is_unique
    with duckdb.connect(str(DB), read_only=True) as con:
        orphans = con.execute(
            "SELECT COUNT(*) FROM shade_observations s LEFT JOIN products p ON s.product_id=p.product_id LEFT JOIN brands b ON s.brand_id=b.brand_id LEFT JOIN markets m ON s.market_id=m.market_id LEFT JOIN sources d ON s.source_id=d.source_id WHERE p.product_id IS NULL OR b.brand_id IS NULL OR m.market_id IS NULL OR d.source_id IS NULL OR p.brand_id<>s.brand_id OR b.source_id<>s.source_id OR m.source_id<>s.source_id"
        ).fetchone()[0]
    assert orphans == 0
    category_keys = c.groupby(["url", "imgSrc"], dropna=False).size()
    unmatched = (
        c.merge(
            b[["url", "imgSrc"]],
            how="left",
            on=["url", "imgSrc"],
            indicator=True,
            validate="many_to_one",
        )
        ._merge.eq("left_only")
        .sum()
    )
    stats = dict(
        raw_profiles=profiles,
        clean_rows=len(loaded),
        excluded_rows=0,
        exclusion_reasons=[],
        invalid_nonmissing_hex=int(
            (
                combined.hex.isna()
                & combined.original_json.map(
                    lambda s: json.loads(s).get("hex") is not None
                )
            ).sum()
        ),
        missing_hex=int(combined.hex.isna().sum()),
        exact_repeat_members=int(combined.exact_repeat_flag.sum()),
        annotation_rows=len(c),
        annotation_unique_swatch_keys=len(category_keys),
        annotation_repeated_key_excess=len(c) - len(category_keys),
        annotation_unmatched_rows=int(unmatched),
        annotated_observations=int(second.categories.notna().sum()),
        join_input_rows=len(combined),
        join_output_rows=len(loaded),
        orphan_or_mismatched_foreign_keys=int(orphans),
        transformations=[
            "Whitespace collapsed; brand keys casefolded within source; no fuzzy or cross-source aliases.",
            "Hex normalized; invalid colors become NULL; observations retained.",
            "HSL lightness recomputed for both sources, 0–100 scale.",
            "Ambiguous repeated 2018 records retained and flagged.",
            "Naming annotations grouped by URL+image before validated one-to-one join.",
            "All original fields preserved in original_json; source_row is a row reference, not an original shade ID.",
        ],
    )
    (REPORTS / "data_profile.json").write_text(
        json.dumps(stats, indent=2, ensure_ascii=False, default=str)
    )
    audits = []

    def audit(metric, expected, actual):
        audits.append(
            dict(
                scope="pipeline",
                metric=metric,
                expected=expected,
                actual=actual,
                passed=expected == actual,
            )
        )

    for source, raw in [("pudding_2018", a), ("pudding_2021", b)]:
        subset = loaded[loaded.source_id.eq(source)]
        audit(source + ":raw_to_clean_rows", len(raw), len(subset))
        audit(
            source + ":raw_brand_count", raw.brand.nunique(), subset.brand_id.nunique()
        )
        audit(
            source + ":raw_product_count",
            len(raw[["brand", "product"]].drop_duplicates()),
            subset.product_id.nunique(),
        )
        audit(
            source + ":repeat_members",
            int(raw.duplicated(keep=False).sum()),
            int(subset.exact_repeat_flag.sum()),
        )
    audit("join_cardinality", len(combined), len(loaded))
    audit("unique_ids", len(loaded), loaded.observation_id.nunique())
    audit("orphan_or_mismatched_keys", 0, int(orphans))
    audit("annotation_join_rows", len(b), len(second))
    audit(
        "annotation_matched_observations",
        len(category_keys),
        int(second.categories.notna().sum()),
    )
    audit("annotation_unmatched", 0, int(unmatched))
    recon = write_reconciliation(loaded, audits)
    engine = Analytics(loaded)
    for name in [
        "source_summary",
        "market_comparison",
        "product_comparison",
        "brand_rankings",
        "narrow_products",
        "naming_patterns",
        "retailer_summary",
    ]:
        engine.query(name).to_csv(REPORTS / (name + ".csv"), index=False)
    engine.close()
    print(
        json.dumps(
            dict(
                rows=len(loaded),
                reconciliation_checks=len(recon),
                failed=int((~recon.passed).sum()),
            ),
            indent=2,
        )
    )
    if not recon.passed.all():
        raise ValueError("Reconciliation failed; inspect reports/reconciliation.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--download", action="store_true")
    run(parser.parse_args().download)
