import pandas as pd
import pytest
from src.clean_data import clean
from src.database import Analytics


@pytest.fixture
def five_shades():
    # Known lightness: black=0, #333333=20, #666666=40, #999999=60, white=100.
    raw = pd.DataFrame(
        dict(
            brand=["A", "A", "B", "B", "B"],
            product=["One", "One", "Two", "Two", "Two"],
            hex=["#000000", "#333333", "#666666", "#999999", "#FFFFFF"],
            name=["zero", "twenty", "forty", "sixty", "white"],
            specific=[None] * 5,
            url=["https://www.ulta.com/one"] * 2 + ["https://www.ulta.com/two"] * 3,
            imgSrc=["img0", "img1", "img2", "img3", "img4"],
            lightness=[0, 0.2, 0.4, 0.6, 1],
        )
    )
    return clean(raw, "pudding_2021")


@pytest.fixture
def engine(five_shades):
    query = Analytics(five_shades)
    yield query
    query.close()
