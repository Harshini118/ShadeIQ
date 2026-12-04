-- Six filtered KPIs. NULL means the denominator is zero.
WITH counts AS (
 SELECT COUNT(*) AS observations, COUNT(DISTINCT brand_id) AS brands,
 COUNT(DISTINCT product_id) AS products, COUNT(hsl_lightness) AS valid FROM active
), bins AS (SELECT unnest(['0–<20','20–<40','40–<60','60–<80','80–100']) AS bin),
distribution AS (
 SELECT bins.bin, COUNT(a.observation_id) AS n FROM bins
 LEFT JOIN active a ON a.lightness_bin=bins.bin GROUP BY bins.bin
)
SELECT observations, brands, products, observations*1.0/NULLIF(products,0) AS avg_shades,
 CASE WHEN valid>0 THEN 100.0*(SELECT COUNT(*) FROM distribution WHERE n>0)/5 END AS category_coverage,
 CASE WHEN valid>0 THEN 100*(1-(SELECT SUM(ABS(n*1.0/valid-0.2)) FROM distribution)/1.6) END AS balance
FROM counts;
