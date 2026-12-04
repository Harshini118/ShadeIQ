# Data sources, attribution and sampling

ShadeIQ uses published data from **The Pudding**, not newly scraped retailer inventory. Raw bytes, original READMEs and the repository MIT license are included under `data/raw/`. `manifest.json` records immutable commit URLs, SHA-256 hashes, retrieval timestamps and file sizes. The pinned commit is `381c59b1f076e68d29c79542e5b3658713f63828`. Retrieval time is not collection time.

## 2018: selected international liquid foundations

[Beauty Brawl](https://pudding.cool/2018/06/makeup-shades/) — story/illustrations Jason Li, code Amber Thomas, assistance Divya Manian. [Original dataset and methods](https://github.com/the-pudding/data/tree/master/makeup-shades).

`shades.csv` contains **625 rows × 10 columns, 36 brands and 39 brand/product pairs**. Collection: **May 2018**, README last modified June 5, 2018. Each row is an observed website foundation swatch. No shade names or shade identifiers are supplied. Brand and product abbreviations are available; they are preserved, not assumed to be globally unique IDs.

The publishers chose bestsellers/recommended brands and selected liquid lines with large shade ranges. This is a purposive sample, with unequal coverage. For the market view, groups 0–4 are US-context reference, bestseller and recommended lines; 5 = Nigeria; 6 = Japan; 7 = India. That mapping is derived from the article and group metadata, not a source country column. It indicates sampling context, not brand nationality or exclusive availability.

| Sampled market | Observations | Brands within market | Product lines |
|---|---:|---:|---:|
| United States | 444 | 16 | 16 |
| Nigeria | 50 | 5 | 6 |
| Japan | 74 | 8 | 8 |
| India | 57 | 9 | 9 |

Within-market brand counts sum above 36 because some brands occur in multiple markets. The original H/S/V are HSV measures, while L is Photoshop-extracted CIE Lab lightness. The README calls L 0–1; actual values range **11–95**, consistent with a 0–100 scale. ShadeIQ preserves these raw values without mixing them with HSL.

Four exact excess rows (eight members) occur for Revlon/ColorStay, Beauty Bakerie/#1 CAKE MIX, Kuddy/Matte Wear and Maybelline/Fit Me Matte. They are flagged and retained: without shade IDs, identical rows could represent distinct shades with identical swatches. Counts measure retained observations, not verified unique shades.

## 2021: US retailer complexion products

[The Naked Truth](https://pudding.cool/2021/03/foundation-names/) — story Ofunne Amaka, data/code Amber Thomas. The article links to the [original foundation-names repository folder](https://github.com/the-pudding/data/tree/master/foundation-names).

`allShades.csv` contains **6,816 rows × 13 columns, 107 brands and 328 brand/product pairs**. Sephora US collection was **January 11, 2021**; Ulta US was **January 18, 2021**. Publisher processing used Playwright and R image/color packages. ShadeIQ downloads their final CSV; it does not run their scraper. Publisher methodology removed transparent/untinted shades and consolidated overlapping retailer products, preferring Ulta. Included out-of-stock shades are not evidence of current availability. README last updated March 17, 2021.

Product titles show foundations, powders, tinted moisturizers and other complexion products. The app therefore labels the sample **complexion products**. There is no reliable structured product-type field; ShadeIQ does not invent one. Retained URLs identify 4,003 Ulta observations and 2,813 Sephora observations. Retailer is provenance after publisher consolidation, not a complete head-to-head inventory comparison. Original source HSL lightness is 0–1. It is retained and a common hex-derived HSL value is calculated independently.

`allCategories.csv` is auxiliary annotation data, **5,307 rows × 9 columns**, describing manually assigned word-name categories. It is not an additional 5,307 observations. Two URL/image keys repeat, so there are **5,305 unique annotated swatches**; all match `allShades.csv`. Category sets are combined before a one-to-one left join. The allShades name field has **1,861 missing values**; specific labels have **1,911 missing values**. The annotation file includes additional names, so “named shade count” and “annotation coverage” are different concepts. ShadeIQ preserves each file's values and does not overwrite source names with annotations.

## Compatible integration and digital appearance

The two source-specific cleaned inputs are inserted with SQL `UNION ALL`. Source/year, provenance, original fields and IDs remain attached. Brands/products are source-scoped: combined totals of 143 brand IDs and 367 product IDs are **not** a claim about 143 unique real-world brands or 367 matched products. There is no forced cross-year join. The legitimate annotation join uses URL + swatch image within the 2021 sample, after key aggregation.

For valid six-digit RGB hex, HSL lightness = `100 × (max(R,G,B) + min(R,G,B)) / 2`, with channels divided by 255. It measures a digital RGB color's position between black and white in the HSL model. It is not CIE Lab L*, perceptual luminance, a validated skin-tone scale, or a measurement of how foundation wears. Camera/image processing, screen settings, undertones, formulation and lighting affect interpretation.

Bins: `[0,20)`, `[20,40)`, `[40,60)`, `[60,80)`, `[80,100]`. These equal-width bins are transparent analytical choices, **not clinical skin-tone categories**. Missing/invalid colors remain observations but are excluded from lightness distributions; they are never assigned to the darkest bin. No actual invalid or missing hex values occur in the supplied snapshots.

No sales, demand, profitability, population demographics or market opportunity values exist. Sparse/absent bins suggest further investigation only. An even distribution across arbitrary bins is not a demographic ideal. These samples cannot establish market growth, historical change, complete national assortments, current inventory, causal naming bias, or complete real-world inclusivity.

## Licensing

The upstream data repository supplies the MIT License, copyright (c) 2019 The Pudding. Its complete notice is redistributed unchanged in `data/raw/PUDDING_LICENSE` and acknowledged in `THIRD_PARTY_NOTICES.md`. Preserve these when sharing. Article text, artwork and brand assets are not relicensed by this project; no article artwork is bundled.
