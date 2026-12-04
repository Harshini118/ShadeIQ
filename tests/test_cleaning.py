import math
import pandas as pd
import pytest
from src.clean_data import (
    valid_hex,
    lightness,
    lightness_bin,
    text,
    clean,
    add_categories,
)


@pytest.mark.parametrize(
    "raw,expected",
    [("abcdef", "#ABCDEF"), ("#abcdef", "#ABCDEF"), (" FFC080 ", "#FFC080")],
)
def test_valid_hex(raw, expected):
    assert valid_hex(raw) == expected


@pytest.mark.parametrize(
    "raw", [None, pd.NA, "", "#123", "#GGGGGG", "#1234567", "##FFFFFF"]
)
def test_invalid_hex(raw):
    assert valid_hex(raw) is None


@pytest.mark.parametrize(
    "color,expected",
    [("#000000", 0), ("#FFFFFF", 100), ("#FF0000", 50), ("#808080", 100 * 128 / 255)],
)
def test_known_lightness(color, expected):
    assert lightness(color) == pytest.approx(expected)


def test_bad_hex_missing_lightness():
    assert math.isnan(lightness("bad"))


@pytest.mark.parametrize(
    "value,expected",
    [
        (0, "0–<20"),
        (19.999, "0–<20"),
        (20, "20–<40"),
        (40, "40–<60"),
        (60, "60–<80"),
        (80, "80–100"),
        (100, "80–100"),
        (-1, None),
        (101, None),
        (float("nan"), None),
    ],
)
def test_bin_boundaries(value, expected):
    assert lightness_bin(value) == expected


def test_missing_and_whitespace():
    assert text(pd.NA) is None
    assert text("  A   Beauty  ") == "A Beauty"
    assert text("NA") is None


def test_equal_hex_different_shades_retained(five_shades):
    raw = pd.DataFrame(
        dict(
            brand=["A", "A"],
            product=["One", "One"],
            hex=["111111", "111111"],
            name=["Alpha", "Beta"],
        )
    )
    out = clean(raw, "pudding_2021")
    assert len(out) == 2 and not out.candidate_repeat_flag.any()


def test_exact_repeats_flagged_not_deleted():
    raw = pd.DataFrame(
        dict(
            brand=["A", "A"],
            product=["One", "One"],
            hex=["111111", "111111"],
            group=[2, 2],
            L=[10, 10],
        )
    )
    out = clean(raw, "pudding_2018")
    assert len(out) == 2 and out.exact_repeat_flag.sum() == 2
    assert out.observation_id.nunique() == 2


def test_identifiers_stable(five_shades):
    assert five_shades.observation_id.is_unique
    assert five_shades.product_id.nunique() == 2
    assert five_shades.brand_id.nunique() == 2


def test_missing_color_retained():
    out = clean(
        pd.DataFrame(dict(brand=["A"], product=["One"], hex=[None])), "pudding_2021"
    )
    assert len(out) == 1 and out.hex.isna().all() and out.hsl_lightness.isna().all()


def test_category_join_aggregates_repeated_swatch(five_shades):
    cats = pd.DataFrame(
        dict(
            url=[five_shades.url.iloc[0]] * 2,
            imgSrc=["img0"] * 2,
            categories=["food, color", "food, drink"],
        )
    )
    out = add_categories(five_shades, cats)
    assert len(out) == 5 and out.categories.iloc[0] == "color, drink, food"
