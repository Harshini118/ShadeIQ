-- Shared calculation for competitive charts and CSV export.
WITH products AS (
 SELECT source_id, collection_year, brand_id, brand, product_id, product, market,
 COUNT(*) AS shades, COUNT(hsl_lightness) AS valid_swatches,
 MIN(hsl_lightness) AS minimum_lightness, MAX(hsl_lightness) AS maximum_lightness,
 COUNT(DISTINCT lightness_bin) AS represented_bins FROM active GROUP BY ALL
), bins AS (SELECT unnest(['0–<20','20–<40','40–<60','60–<80','80–100']) AS bin),
bin_counts AS (
 SELECT p.product_id, bins.bin, COUNT(a.observation_id) AS n
 FROM products p CROSS JOIN bins LEFT JOIN active a
 ON a.product_id=p.product_id AND a.lightness_bin=bins.bin GROUP BY ALL
), deviations AS (
 SELECT c.product_id, SUM(ABS(c.n*1.0/NULLIF(p.valid_swatches,0)-0.2)) AS deviation
 FROM bin_counts c INNER JOIN products p ON c.product_id=p.product_id GROUP BY c.product_id
)
SELECT p.*, maximum_lightness-minimum_lightness AS lightness_span,
 CASE WHEN valid_swatches>0 THEN represented_bins*20.0 END AS category_coverage,
 CASE WHEN valid_swatches>0 THEN 100*(1-deviation/1.6) END AS balance
FROM products p LEFT JOIN deviations d ON p.product_id=d.product_id
ORDER BY shades DESC, brand, product;
