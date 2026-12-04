-- Totals of observations; combined counts do not estimate unique global products.
SELECT source_id, collection_year, COUNT(*) AS observations,
 COUNT(DISTINCT brand_id) AS source_scoped_brands, COUNT(DISTINCT product_id) AS source_scoped_products,
 COUNT(DISTINCT market) AS sampled_markets, COUNT(hex) AS valid_hex
FROM active GROUP BY ALL ORDER BY collection_year;
