SELECT substr(production_date,1,7) AS month,line_id,
 SUM(produced_units) produced_units,SUM(defective_units) defective_units,SUM(rejected_units) rejected_units,
 1.0*SUM(defective_units)/NULLIF(SUM(produced_units),0) packaging_defect_rate,
 1.0*SUM(rejected_units)/NULLIF(SUM(produced_units),0) rejection_rate,
 SUM(accepted_units) accepted_production_volume,
 SUM(planned_downtime_min+unplanned_downtime_min) downtime_duration,
 SUM(planned_downtime_min) planned_downtime,SUM(unplanned_downtime_min) unplanned_downtime
FROM batch_quality GROUP BY month,line_id ORDER BY month,line_id;
