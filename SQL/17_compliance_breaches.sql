SELECT
  Compliance_Breach_Type,
  Risk_Level,
  COUNT(*) AS requests
FROM banking_operations
WHERE Compliance_Breach_Type <> 'None'
GROUP BY Compliance_Breach_Type, Risk_Level
ORDER BY requests DESC;
