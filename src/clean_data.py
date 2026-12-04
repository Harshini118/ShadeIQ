"""Lossless observation cleaning. Ambiguous 2018 repeats are flagged, not deleted."""

import hashlib
import json
import math
import re
from urllib.parse import urlparse
import pandas as pd
from src.config import RAW, BINS


def text(value):
    if pd.isna(value) or str(value).strip() in ("", "NA"):
        return None
    return " ".join(str(value).split())


def snake(name):
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower().strip().replace(" ", "_")


def valid_hex(value):
    if value is None or pd.isna(value):
        return None
    value = str(value).strip().removeprefix("#")
    return "#" + value.upper() if re.fullmatch(r"[0-9a-fA-F]{6}", value) else None


def lightness(value):
    value = valid_hex(value)
    if value is None:
        return float("nan")
    rgb = [int(value[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return 100 * (max(rgb) + min(rgb)) / 2


def lightness_bin(value):
    if pd.isna(value) or not 0 <= value <= 100:
        return None
    return BINS[min(int(value // 20), 4)]


def identifier(*parts):
    # Length-prefixed JSON avoids ambiguous concatenations. Hash is deterministic.
    return hashlib.sha256(json.dumps(parts, ensure_ascii=False).encode()).hexdigest()[
        :24
    ]


def load_raw(filename):
    return pd.read_csv(
        RAW / filename, dtype="string", keep_default_na=False, na_values=["", "NA"]
    )


def profile(frame):
    return dict(
        rows=len(frame),
        columns=len(frame.columns),
        column_names=list(frame.columns),
        inferred_dtypes={c: str(frame[c].dtype) for c in frame},
        missing={c: int(frame[c].isna().sum()) for c in frame},
        unique_brands=int(frame.brand.nunique()),
        brand_product_pairs=len(frame[["brand", "product"]].drop_duplicates()),
        brands=sorted(frame.brand.dropna().unique().tolist()),
        products=frame[["brand", "product"]].drop_duplicates().to_dict("records"),
        exact_duplicate_excess=int(frame.duplicated().sum()),
        exact_duplicate_members=int(frame.duplicated(keep=False).sum()),
    )


def clean(frame, source_id):
    original = frame.copy()
    frame = frame.copy()
    # Prefix raw metadata so H (HSV hue) is not mistaken for a shared metric.
    frame.columns = [snake(c) for c in frame.columns]
    rows = []
    exact = original.duplicated(keep=False)
    for pos, (_, row) in enumerate(frame.iterrows()):
        brand, product = text(row.get("brand")), text(row.get("product"))
        is2018 = source_id == "pudding_2018"
        group = int(row["group"]) if is2018 else None
        market = (
            {5: "Nigeria", 6: "Japan", 7: "India"}.get(group, "United States")
            if is2018
            else "United States"
        )
        url = text(row.get("url"))
        host = urlparse(url).hostname if url else ""
        retailer = (
            "Ulta"
            if host and host.endswith("ulta.com")
            else (
                "Sephora"
                if host and host.endswith("sephora.com")
                else "Brand websites" if is2018 else "Unknown"
            )
        )
        hex_color = valid_hex(row.get("hex"))
        l = lightness(hex_color)
        name, specific = text(row.get("name")), text(row.get("specific"))
        # No source shade identifier exists in 2018; the row reference is not a shade name.
        display = (
            " · ".join(x for x in [specific, name] if x)
            or text(row.get("description"))
            or f"Source row {pos+1} (unnamed)"
        )
        bkey = identifier(source_id, brand.casefold() if brand else None)
        pkey = identifier(
            source_id, bkey, product.casefold() if product else None, market
        )
        rows.append(
            dict(
                observation_id=identifier(source_id, pos + 1),
                source_id=source_id,
                source_row=pos + 1,
                collection_year=2018 if is2018 else 2021,
                brand_id=bkey,
                brand=brand,
                product_id=pkey,
                product=product,
                market_id=identifier(source_id, market, retailer),
                market=market,
                retailer=retailer,
                collection_date=(
                    "2018-05"
                    if is2018
                    else (
                        "2021-01-18"
                        if retailer == "Ulta"
                        else "2021-01-11" if retailer == "Sephora" else None
                    )
                ),
                shade_name=name,
                shade_specific=specific,
                shade_label=display,
                hex=hex_color,
                hsl_lightness=l,
                lightness_bin=lightness_bin(l),
                source_lightness=text(row.get("l" if is2018 else "lightness")),
                source_lightness_model=(
                    "CIE Lab L (raw scale 0–100)" if is2018 else "HSL (0–1)"
                ),
                source_group=group,
                source_brand_code=text(row.get("brand_short")),
                source_product_code=text(row.get("product_short")),
                url=url,
                img_src=text(row.get("img_src")),
                exact_repeat_flag=bool(exact.iloc[pos]),
                categories=None,
                original_json=json.dumps(
                    {
                        k: None if pd.isna(v) else str(v)
                        for k, v in original.iloc[pos].items()
                    },
                    ensure_ascii=False,
                ),
            )
        )
    out = pd.DataFrame(rows)
    # Named records can be investigated by label; hex alone never identifies a shade.
    out["candidate_repeat_flag"] = out.duplicated(
        ["source_id", "product_id", "shade_label", "hex", "url", "img_src"], keep=False
    )
    return out


def add_categories(shades, categories):
    categories = categories.copy()
    categories.columns = [snake(c) for c in categories.columns]

    # The same swatch has two rows in two cases. Aggregate annotations before joining.
    def union_names(values):
        return ", ".join(
            sorted(
                {
                    part.strip()
                    for v in values.dropna()
                    for part in v.split(",")
                    if part.strip()
                }
            )
        )

    annotations = (
        categories.groupby(["url", "img_src"], dropna=False)
        .categories.agg(union_names)
        .reset_index()
    )
    out = shades.drop(columns="categories").merge(
        annotations, how="left", on=["url", "img_src"], validate="one_to_one"
    )
    assert len(out) == len(shades)
    return out
