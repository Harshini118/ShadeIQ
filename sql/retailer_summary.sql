-- Retained provenance after the publishers consolidated retailer products.
SELECT source_id, retailer, collection_date, COUNT(*) AS observations,
 COUNT(DISTINCT product_id) AS products FROM active GROUP BY ALL ORDER BY source_id, retailer;
