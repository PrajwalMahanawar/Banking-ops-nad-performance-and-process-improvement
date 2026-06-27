SELECT
  Month,
  COUNT(*) AS requests,
  ROUND(AVG(Resolution_Time_Hours), 2) AS avg_resolution_hours,
  ROUND(100.0 * SUM(CASE WHEN SLA_Met = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS sla_percent,
  SUM(CASE WHEN Complaint = 'Yes' THEN 1 ELSE 0 END) AS complaints
FROM banking_operations
GROUP BY Month
ORDER BY Month;
