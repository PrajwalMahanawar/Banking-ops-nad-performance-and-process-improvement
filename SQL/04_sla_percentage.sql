SELECT
  ROUND(100.0 * SUM(CASE WHEN SLA_Met = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS sla_percent
FROM banking_operations;
