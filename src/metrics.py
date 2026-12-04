"""Shared filters, independent pandas reconciliation, safe CSV exports."""

import pandas as pd
from src.config import BINS


def filter_data(
    frame,
    sources=None,
    brands=None,
    products=None,
    markets=None,
    bounds=(0, 100),
    include_missing=True,
):
    out = frame.copy()
    for column, values in [
        ("source_id", sources),
        ("brand_id", brands),
        ("product_id", products),
        ("market", markets),
    ]:
        if values is not None:
            out = out[out[column].isin(values)]
    keep = out.hsl_lightness.between(*bounds)
    if include_missing:
        keep |= out.hsl_lightness.isna()
    return out[keep].copy()


def pandas_kpis(frame):
    n, products = len(frame), frame.product_id.nunique()
    valid = frame.hsl_lightness.notna().sum()
    counts = frame.lightness_bin.value_counts().reindex(BINS, fill_value=0)
    return dict(
        observations=n,
        brands=frame.brand_id.nunique(),
        products=products,
        avg_shades=n / products if products else None,
        category_coverage=float((counts > 0).sum() / 5 * 100) if valid else None,
        balance=(
            float((1 - (counts / valid - 0.2).abs().sum() / 1.6) * 100)
            if valid
            else None
        ),
    )


def comparison_csv(frame):
    # Escape spreadsheet formulas in source text while keeping metrics numeric.
    safe = frame.copy()
    for col in safe.select_dtypes(include=["object", "str", "string"]).columns:
        safe[col] = safe[col].map(
            lambda v: (
                "'" + v
                if isinstance(v, str) and v.startswith(("=", "+", "-", "@"))
                else v
            )
        )
    return safe.to_csv(index=False).encode("utf-8")
