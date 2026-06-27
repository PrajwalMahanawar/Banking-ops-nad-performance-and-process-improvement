SELECT
  Customer_ID,
  COUNT(*) AS high_risk_requests,
  SUM(CASE WHEN Verification_Status = 'Failed' THEN 1 ELSE 0 END) AS failed_verifications,
  SUM(CASE WHEN Complaint = 'Yes' THEN 1 ELSE 0 END) AS complaints,
  ROUND(AVG(Resolution_Time_Hours), 2) AS avg_resolution_hours
FROM banking_operations
WHERE Risk_Level = 'High'
GROUP BY Customer_ID
HAVING COUNT(*) >= 1
ORDER BY high_risk_requests DESC, failed_verifications DESC
LIMIT 50;
