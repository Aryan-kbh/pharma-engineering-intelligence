SELECT c.category_id,c.category_name,COALESCE(SUM(f.defective_units),0) defective_units
FROM defect_categories c LEFT JOIN defects f USING(category_id)
GROUP BY c.category_id,c.category_name ORDER BY c.category_id;
