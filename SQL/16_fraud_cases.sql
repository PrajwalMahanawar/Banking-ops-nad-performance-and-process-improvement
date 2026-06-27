SELECT
  Team,
  COUNT(*) AS fraud_requests,
  ROUND(AVG(Resolution_Time_Hours), 2) AS avg_resolution_hours,
  ROUND(100.0 * SUM(CASE WHEN SLA_Met = 'No' THEN 1 ELSE 0 END) / COUNT(*), 2) AS breach_percent
FROM banking_operations
WHERE Product = 'Fraud Query' OR Request_Type = 'Fraud Investigation'
GROUP BY Team
ORDER BY avg_resolution_hours DESC;
