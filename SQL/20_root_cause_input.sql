SELECT
  Request_Type,
  Verification_Status,
  Escalated,
  SLA_Met,
  Complaint,
  COUNT(*) AS cases,
  ROUND(AVG(Handling_Time_Minutes), 2) AS avg_handling_minutes,
  ROUND(AVG(Resolution_Time_Hours), 2) AS avg_resolution_hours
FROM banking_operations
GROUP BY Request_Type, Verification_Status, Escalated, SLA_Met, Complaint
ORDER BY cases DESC;
