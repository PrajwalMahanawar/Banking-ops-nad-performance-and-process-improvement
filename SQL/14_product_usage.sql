SELECT
  Product,
  COUNT(*) AS requests,
  ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM banking_operations), 2) AS mix_percent,
  ROUND(AVG(Customer_Satisfaction), 2) AS avg_csat
FROM banking_operations
GROUP BY Product
ORDER BY requests DESC;
