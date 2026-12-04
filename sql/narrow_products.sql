-- Five valid swatches minimum for this investigation list.
SELECT source_id, brand, product_id, product, market, COUNT(*) AS shades,
 COUNT(hsl_lightness) AS valid_swatches, MAX(hsl_lightness)-MIN(hsl_lightness) AS span
FROM active GROUP BY ALL HAVING COUNT(hsl_lightness)>=5 ORDER BY span, brand;
