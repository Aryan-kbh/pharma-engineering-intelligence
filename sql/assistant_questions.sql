-- Examples for Phase 3. Run each SELECT independently in read-only mode.
-- Q1: last calendar month relative to fixed snapshot.
SELECT line_id,SUM(defective_units) AS defective_units,SUM(produced_units) AS produced_units,
 1.0*SUM(defective_units)/NULLIF(SUM(produced_units),0) AS defect_rate
FROM batch_quality,snapshot
WHERE production_date>=date(as_of_date,'start of month','-1 month') AND production_date<date(as_of_date,'start of month')
GROUP BY line_id ORDER BY defect_rate DESC,line_id LIMIT 1;
-- Q2: open actions strictly past their deadline
SELECT action_id,owner_id,due_date,action_type,project_id,deviation_id
FROM actions,snapshot WHERE completion_date IS NULL AND due_date<as_of_date ORDER BY due_date,action_id;
-- Q3: on-time completed milestones
SELECT COUNT(*) AS on_time_completed FROM milestones WHERE completion_date<=due_date;
-- Q4: recurring deviations grouped by associated line and category
SELECT line_id,category_id,COUNT(*) AS recurring_deviations FROM deviations JOIN batches USING(batch_id)
WHERE repeat_issue=1 GROUP BY line_id,category_id ORDER BY recurring_deviations DESC,line_id,category_id;
-- Q5: active projects that are past planned end or have an overdue milestone/action
SELECT p.project_id,p.project_name,p.planned_end FROM projects p,snapshot s
WHERE p.status='Active' AND (p.planned_end<s.as_of_date OR EXISTS(
 SELECT 1 FROM milestones m WHERE m.project_id=p.project_id AND m.completion_date IS NULL AND m.due_date<s.as_of_date
) OR EXISTS(SELECT 1 FROM actions a WHERE a.project_id=p.project_id AND a.completion_date IS NULL AND a.due_date<s.as_of_date))
ORDER BY p.planned_end,p.project_id;
