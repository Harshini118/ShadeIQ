# Data dictionary

Every row is a retained **source observation**, not a person, sale or proven unique shade. See DATA_SOURCES.md for collection dates, methods and limitations. Original values are retained in raw files and `original_json`.

## Relational schema

- `sources`: source_id (PK), collection_year, label, article_url.
- `brands`: brand_id (PK), source_id (FK), normalized brand display name. Casefolding determines identity only within the source; no fuzzy brand matching.
- `products`: product_id (PK), brand_id (FK), product display name. ID input: source + brand ID + normalized product name + sampled market. Market stays on the observation/market dimension; product keys are market-scoped.
- `markets`: market_id (PK), source_id (FK), market, retailer. ID includes source, market, retailer. Retailer is original collection provenance.
- `shade_observations`: fact table below. `observations` view inner-joins dimensions, including product-to-brand consistency.

IDs are deterministic SHA-256 prefixes of JSON-encoded key inputs, 24 hex characters. PK constraints and tests detect collisions/duplicates. Observation IDs use source + original 1-based data-row number; row number is a generated reference, not a publisher ID. They remain stable while pinned source order stays fixed.

| Fact field(s) | Type | Meaning / missing handling |
|---|---|---|
| observation_id | VARCHAR PK | Source + data-row reference |
| source_id, brand_id, product_id, market_id | VARCHAR FK | Relationships to dimensions |
| source_row | INTEGER | 1-based data row, excluding header |
| collection_date | VARCHAR | 2018-05 (month precision), 2021-01-11 or 2021-01-18; not a manufactured 2018 exact day |
| shade_name | VARCHAR nullable | Original 2021 word name; absent in 2018 |
| shade_specific | VARCHAR nullable | Original number/letter label, preserved as text |
| shade_label | VARCHAR | Specific + name, else description, else clearly marked source-row reference |
| hex | VARCHAR nullable | Validated uppercase #RRGGBB; invalid/missing → NULL |
| hsl_lightness | DOUBLE nullable | Common hex-derived HSL L on 0–100 |
| lightness_bin | VARCHAR nullable | Five documented bins; NULL when lightness unavailable |
| source_lightness | VARCHAR | Original unscaled value, retained losslessly |
| source_lightness_model | VARCHAR | 2018 CIE Lab (observed 0–100); 2021 HSL (0–1) |
| source_group | INTEGER nullable | Publisher 2018 sampling group (0–7) |
| source_brand_code, source_product_code | VARCHAR nullable | Publisher 2018 abbreviations |
| url, img_src | VARCHAR nullable | 2021 product/image URLs, not scraped anew |
| exact_repeat_flag | BOOLEAN | Every member of an exact raw-row repeat group |
| candidate_repeat_flag | BOOLEAN | Repeated source/product/shade-label/hex/URL/image composite; flags only, no deletion |
| categories | VARCHAR nullable | Union of publisher annotations for the URL/image key; overlapping multi-label categories |
| original_json | VARCHAR | All original source columns and values, including HSV, description, alt text and colorspace |

Missing text stays null rather than “unknown” synthetic identity. No rows in these snapshots lack brand or product, so future sources with missing identities need explicit review before changing the key policy. Unknown retailer provenance remains labeled Unknown, not an invented collection date.

## Raw schemas and inferred types

The lossless loader reads columns as strings, recognizes only empty/NA values as null, then derives analytical types. Profiles below separately show pandas-inferred types from the original files.

### 2018: 625 × 10

| Column | Inferred type | Missing |
|---|---|---:|
| `brand` | str | 0 |
| `brand_short` | str | 0 |
| `product` | str | 0 |
| `product_short` | str | 0 |
| `hex` | str | 0 |
| `H` | float64 | 12 |
| `S` | float64 | 12 |
| `V` | float64 | 12 |
| `L` | int64 | 0 |
| `group` | int64 | 0 |

### 2021: 6,816 × 13

| Column | Inferred type | Missing |
|---|---|---:|
| `brand` | str | 0 |
| `product` | str | 0 |
| `url` | str | 0 |
| `description` | str | 0 |
| `imgSrc` | str | 0 |
| `imgAlt` | str | 0 |
| `name` | str | 1861 |
| `specific` | str | 1911 |
| `colorspace` | str | 0 |
| `hex` | str | 0 |
| `hue` | float64 | 0 |
| `sat` | float64 | 0 |
| `lightness` | float64 | 0 |

### 2021_annotations: 5,307 × 9

| Column | Inferred type | Missing |
|---|---|---:|
| `brand` | str | 0 |
| `product` | str | 0 |
| `url` | str | 0 |
| `imgSrc` | str | 0 |
| `name` | str | 0 |
| `categories` | str | 0 |
| `specific` | str | 1909 |
| `hex` | str | 0 |
| `lightness` | float64 | 0 |

