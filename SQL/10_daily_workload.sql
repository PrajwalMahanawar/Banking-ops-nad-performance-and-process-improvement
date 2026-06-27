SELECT
  DATE(Date) AS work_date,
  COUNT(*) AS requests,
  ROUND(AVG(Handling_Time_Minutes), 2) AS avg_handling_minutes
FROM banking_operations
GROUP BY DATE(Date)
ORDER BY work_date;
