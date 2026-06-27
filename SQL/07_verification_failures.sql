SELECT
  Request_Type,
  COUNT(*) AS requests,
  SUM(CASE WHEN Verification_Status = 'Failed' THEN 1 ELSE 0 END) AS failed_verifications,
  ROUND(100.0 * SUM(CASE WHEN Verification_Status = 'Failed' THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_percent
FROM banking_operations
GROUP BY Request_Type
ORDER BY failure_percent DESC;
