SELECT
  Request_Type,
  COUNT(*) AS requests,
  ROUND(AVG(Handling_Time_Minutes), 2) AS avg_handling_minutes,
  ROUND(100.0 * SUM(CASE WHEN Escalated = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS escalation_percent,
  ROUND(100.0 * SUM(CASE WHEN SLA_Met = 'No' THEN 1 ELSE 0 END) / COUNT(*), 2) AS breach_percent
FROM banking_operations
GROUP BY Request_Type
HAVING requests >= 500 AND escalation_percent < 20
ORDER BY requests DESC, avg_handling_minutes DESC;
