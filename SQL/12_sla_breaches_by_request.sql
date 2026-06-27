SELECT
  Request_Type,
  Product,
  COUNT(*) AS requests,
  SUM(CASE WHEN SLA_Met = 'No' THEN 1 ELSE 0 END) AS sla_breaches,
  ROUND(100.0 * SUM(CASE WHEN SLA_Met = 'No' THEN 1 ELSE 0 END) / COUNT(*), 2) AS breach_percent
FROM banking_operations
GROUP BY Request_Type, Product
HAVING COUNT(*) >= 100
ORDER BY breach_percent DESC;
