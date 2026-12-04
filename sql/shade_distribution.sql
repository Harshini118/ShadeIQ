-- Missing swatches excluded from percentage denominator.
WITH bins AS (SELECT unnest(['0–<20','20–<40','40–<60','60–<80','80–100']) AS bin),
counts AS (SELECT bins.bin, COUNT(a.observation_id) AS shades FROM bins
 LEFT JOIN active a ON a.lightness_bin=bins.bin GROUP BY bins.bin)
SELECT bin, shades, 100.0*shades/NULLIF(SUM(shades) OVER (),0) AS percent
FROM counts ORDER BY bin;
