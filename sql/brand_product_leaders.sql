-- Rank product lines within each source and brand.
WITH sizes AS (
 SELECT source_id, brand_id, brand, product_id, product, COUNT(*) AS shades FROM active GROUP BY ALL
)
SELECT *, DENSE_RANK() OVER (PARTITION BY source_id,brand_id ORDER BY shades DESC) AS brand_rank
FROM sizes ORDER BY source_id,brand,brand_rank;
