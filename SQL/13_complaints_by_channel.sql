SELECT
  Channel,
  COUNT(*) AS requests,
  SUM(CASE WHEN Complaint = 'Yes' THEN 1 ELSE 0 END) AS complaints,
  ROUND(100.0 * SUM(CASE WHEN Complaint = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS complaint_percent,
  ROUND(AVG(Customer_Satisfaction), 2) AS avg_csat
FROM banking_operations
GROUP BY Channel
ORDER BY complaint_percent DESC;
