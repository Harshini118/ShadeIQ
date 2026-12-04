-- Explicit heuristic: zero or less than 10% of valid swatches.
WITH bins AS (SELECT unnest(['0–<20','20–<40','40–<60','60–<80','80–100']) AS bin),
products AS (SELECT DISTINCT source_id, brand, product_id, product, market FROM active),
counts AS (
 SELECT p.*, bins.bin, COUNT(a.observation_id) AS shades
 FROM products p CROSS JOIN bins LEFT JOIN active a
 ON p.product_id=a.product_id AND bins.bin=a.lightness_bin GROUP BY ALL
), proportions AS (
 SELECT *, SUM(shades) OVER (PARTITION BY product_id) AS valid,
 shades*1.0/NULLIF(SUM(shades) OVER (PARTITION BY product_id),0) AS share FROM counts
)
SELECT *, CASE WHEN shades=0 THEN 'Absent' WHEN share<0.10 THEN 'Sparse (<10%)' ELSE 'Present' END AS status
FROM proportions WHERE valid>0 ORDER BY brand, product, bin;
