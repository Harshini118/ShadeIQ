# Data profiling report

Generated from original files before cleaning; detailed types, per-column missing counts, full brand/product lists and transformations are in [data_profile.json](data_profile.json). Data source methodology and geographic mapping are in [DATA_SOURCES.md](../DATA_SOURCES.md).

| File | Rows | Columns | Brands | Brand/product pairs | Exact duplicate excess | Exact repeat members |
|---|---:|---:|---:|---:|---:|---:|
| 2018 | 625 | 10 | 36 | 39 | 4 | 8 |
| 2021 | 6,816 | 13 | 107 | 328 | 0 | 0 |
| 2021_annotations | 5,307 | 9 | 93 | 270 | 0 | 0 |

No observation rows excluded. 2018 has 12 missing entries each in H, S, V and no provided shade names. 2021 has 1,861 missing word names and 1,911 missing specific labels. All 7,441 observation hex codes validate. The 5,307 annotation rows represent 5,305 URL/image keys, all matched, with no observation multiplication. Raw files remain unchanged. All source fields are also retained in original_json.

Missing values are retained as NULL. Invalid colors would become NULL while keeping their observation; missing colors would be excluded only from color-based metrics. Shades sharing colors are retained. Four ambiguous exact excess 2018 rows remain flagged. The observation view has 7,441 unique generated IDs and no orphan/mismatched relationships.
