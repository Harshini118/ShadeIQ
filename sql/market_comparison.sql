-- Only the selected 2018 sample, not national estimates.
SELECT market, COUNT(*) AS observations, COUNT(DISTINCT brand_id) AS brands,
 COUNT(DISTINCT product_id) AS products, AVG(hsl_lightness) AS mean_lightness,
 MIN(hsl_lightness) AS minimum_lightness, MAX(hsl_lightness) AS maximum_lightness
FROM active WHERE collection_year=2018 GROUP BY market ORDER BY observations DESC;
