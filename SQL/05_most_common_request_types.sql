SELECT Request_Type, COUNT(*) AS requests
FROM banking_operations
GROUP BY Request_Type
ORDER BY requests DESC;
