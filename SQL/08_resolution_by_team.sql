SELECT
  Team,
  COUNT(*) AS requests,
  ROUND(AVG(Resolution_Time_Hours), 2) AS avg_resolution_hours,
  ROUND(AVG(Handling_Time_Minutes), 2) AS avg_handling_minutes
FROM banking_operations
GROUP BY Team
ORDER BY avg_resolution_hours DESC;
