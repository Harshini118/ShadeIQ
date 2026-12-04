-- Source-specific assortment size, not sales or demand.
SELECT source_id, collection_year, brand_id, brand, COUNT(*) AS shades,
 COUNT(DISTINCT product_id) AS product_lines,
 COUNT(*)*1.0/COUNT(DISTINCT product_id) AS average_shades
FROM active GROUP BY ALL ORDER BY shades DESC, brand;
