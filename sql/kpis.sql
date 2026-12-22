-- Independently expressed calculations: one row per metric; null for empty denominators.
WITH batch_totals AS (
 SELECT SUM(produced_units) produced, SUM(accepted_units) accepted, SUM(rejected_units) rejected,
 SUM(planned_downtime_min) planned, SUM(unplanned_downtime_min) unplanned FROM batches
), defect_total AS (SELECT SUM(defective_units) defective FROM defects)
SELECT 'produced_units' metric, COALESCE(produced,0) value FROM batch_totals
UNION ALL SELECT 'defective_units', COALESCE(defective,0) FROM defect_total
UNION ALL SELECT 'rejected_units', COALESCE(rejected,0) FROM batch_totals
UNION ALL SELECT 'packaging_defect_rate', 1.0*COALESCE(defective,0)/NULLIF(produced,0) FROM batch_totals,defect_total
UNION ALL SELECT 'rejection_rate', 1.0*rejected/NULLIF(produced,0) FROM batch_totals
UNION ALL SELECT 'accepted_production_volume',COALESCE(accepted,0) FROM batch_totals
UNION ALL SELECT 'downtime_duration',COALESCE(planned,0)+COALESCE(unplanned,0) FROM batch_totals
UNION ALL SELECT 'planned_downtime',COALESCE(planned,0) FROM batch_totals
UNION ALL SELECT 'unplanned_downtime',COALESCE(unplanned,0) FROM batch_totals
UNION ALL SELECT 'recurring_quality_issues',COUNT(*) FROM deviations WHERE repeat_issue=1
UNION ALL SELECT 'active_engineering_projects',COUNT(*) FROM projects WHERE status='Active'
UNION ALL SELECT 'project_completion_rate',1.0*(SELECT COUNT(*) FROM projects WHERE status='Completed')/NULLIF(COUNT(*),0) FROM projects
UNION ALL SELECT 'on_time_project_completion',1.0*SUM(CASE WHEN actual_end<=planned_end THEN 1 ELSE 0 END)/NULLIF(COUNT(*),0) FROM projects WHERE status='Completed'
UNION ALL SELECT 'on_time_milestone_completion',1.0*SUM(CASE WHEN completion_date<=due_date THEN 1 ELSE 0 END)/NULLIF(COUNT(*),0) FROM milestones WHERE status='Completed'
UNION ALL SELECT 'open_deviations',COUNT(*) FROM deviations WHERE resolved_date IS NULL
UNION ALL SELECT 'overdue_deviations',COUNT(*) FROM deviations,snapshot WHERE resolved_date IS NULL AND due_date<as_of_date
UNION ALL SELECT 'outstanding_engineering_actions',COUNT(*) FROM actions WHERE completion_date IS NULL
UNION ALL SELECT 'overdue_actions',COUNT(*) FROM actions,snapshot WHERE completion_date IS NULL AND due_date<as_of_date
UNION ALL SELECT 'average_issue_resolution_time',AVG(julianday(resolved_date)-julianday(discovered_date)) FROM deviations WHERE resolved_date IS NOT NULL
UNION ALL SELECT 'corrective_action_completion_rate',1.0*SUM(CASE WHEN completion_date IS NOT NULL THEN 1 ELSE 0 END)/NULLIF(COUNT(*),0) FROM actions WHERE action_type='Corrective';
