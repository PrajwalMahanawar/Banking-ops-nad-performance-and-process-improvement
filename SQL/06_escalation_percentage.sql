SELECT
  ROUND(100.0 * SUM(CASE WHEN Escalated = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS escalation_percent
FROM banking_operations;
