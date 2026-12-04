-- Counts within the current filter.
SELECT source_id, COUNT(*) AS retained_rows,
 SUM(CASE WHEN shade_name IS NULL THEN 1 ELSE 0 END) AS missing_word_names,
 SUM(CASE WHEN hex IS NULL THEN 1 ELSE 0 END) AS unavailable_hex,
 SUM(CASE WHEN hsl_lightness IS NULL THEN 1 ELSE 0 END) AS missing_lightness,
 SUM(CASE WHEN exact_repeat_flag THEN 1 ELSE 0 END) AS exact_repeat_members,
 SUM(CASE WHEN candidate_repeat_flag THEN 1 ELSE 0 END) AS candidate_repeat_members
FROM active GROUP BY source_id ORDER BY source_id;
