-- Reconstruct the recurrence rule independently, including deterministic same-day ordering.
SELECT d.deviation_id, CASE WHEN EXISTS (
 SELECT 1 FROM deviations prior JOIN batches pb ON pb.batch_id=prior.batch_id
 WHERE pb.line_id=b.line_id AND prior.category_id=d.category_id
 AND (prior.discovered_date<d.discovered_date OR (prior.discovered_date=d.discovered_date AND prior.deviation_id<d.deviation_id))
 AND julianday(d.discovered_date)-julianday(prior.discovered_date) BETWEEN 0 AND s.repeat_window_days
) THEN 1 ELSE 0 END AS repeat_issue
FROM deviations d JOIN batches b ON d.batch_id=b.batch_id CROSS JOIN snapshot s ORDER BY d.deviation_id;
