-- Proxy for queue size: requests opened minus requests likely resolved within the same date.
SELECT
  DATE(Date) AS work_date,
  COUNT(*) AS opened_requests,
  SUM(CASE WHEN Resolution_Time_Hours <= 24 THEN 1 ELSE 0 END) AS same_day_resolved,
  COUNT(*) - SUM(CASE WHEN Resolution_Time_Hours <= 24 THEN 1 ELSE 0 END) AS estimated_queue_carryover
FROM banking_operations
GROUP BY DATE(Date)
ORDER BY work_date;
