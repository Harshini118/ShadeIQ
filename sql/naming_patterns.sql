-- Multi-label annotations: category shares may sum above 100%.
WITH labels AS (
 SELECT observation_id, lightness_bin, TRIM(unnest(string_split(categories, ','))) AS category
 FROM active WHERE collection_year=2021 AND categories IS NOT NULL AND lightness_bin IS NOT NULL
), unique_labels AS (SELECT DISTINCT observation_id, lightness_bin, category FROM labels),
denominators AS (
 SELECT lightness_bin, COUNT(*) AS annotated_shades FROM active
 WHERE collection_year=2021 AND categories IS NOT NULL AND lightness_bin IS NOT NULL GROUP BY lightness_bin
)
SELECT l.lightness_bin, l.category, COUNT(*) AS memberships,
 MAX(d.annotated_shades) AS annotated_shades,
 COUNT(*)*100.0/MAX(d.annotated_shades) AS percent_within_bin
FROM unique_labels l INNER JOIN denominators d ON l.lightness_bin=d.lightness_bin
GROUP BY l.lightness_bin,l.category ORDER BY l.category,l.lightness_bin;
