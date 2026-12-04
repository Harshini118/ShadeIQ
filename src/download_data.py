"""Download immutable original files; no retailer scraping or API keys."""

import hashlib
import json
from datetime import datetime, timezone
from urllib.request import urlopen
from src.config import RAW

COMMIT = "381c59b1f076e68d29c79542e5b3658713f63828"
FILES = {
    "2018_shades.csv": "makeup-shades/shades.csv",
    "2018_README.md": "makeup-shades/README.md",
    "allShades.csv": "foundation-names/allShades.csv",
    "allCategories.csv": "foundation-names/allCategories.csv",
    "2021_README.md": "foundation-names/README.md",
    "allShades.R": "foundation-names/allShades.R",
    "PUDDING_LICENSE": "LICENSE",
}


def download():
    RAW.mkdir(parents=True, exist_ok=True)
    manifest = []
    for filename, path in FILES.items():
        url = f"https://raw.githubusercontent.com/the-pudding/data/{COMMIT}/{path}"
        with urlopen(url, timeout=60) as response:
            content = response.read()
        (RAW / filename).write_bytes(content)
        manifest.append(
            dict(
                file=filename,
                url=url,
                commit=COMMIT,
                bytes=len(content),
                sha256=hashlib.sha256(content).hexdigest(),
                downloaded_at_utc=datetime.now(timezone.utc).isoformat(),
            )
        )
    (RAW / "manifest.json").write_text(json.dumps(manifest, indent=2))
    return manifest


if __name__ == "__main__":
    download()
