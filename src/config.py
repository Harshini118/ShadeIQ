"""Paths and deliberately simple analytical definitions."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
PROCESSED = ROOT / "data/processed"
REPORTS = ROOT / "reports"
DB = PROCESSED / "shadeiq.duckdb"
SQL = ROOT / "sql"
BINS = ["0–<20", "20–<40", "40–<60", "60–<80", "80–100"]
SOURCE_LABELS = {
    "pudding_2018": "2018 · Selected international foundations",
    "pudding_2021": "2021 · US retailer complexion products",
}
