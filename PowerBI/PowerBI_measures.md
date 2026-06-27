# Power BI Measures

Create a table from `Data/banking_operations_20000.csv`, then add these DAX measures.

```DAX
Total Requests = COUNTROWS('banking_operations_20000')

Avg Resolution Time = AVERAGE('banking_operations_20000'[Resolution_Time_Hours])

Avg Handling Time = AVERAGE('banking_operations_20000'[Handling_Time_Minutes])

SLA % =
DIVIDE(
    CALCULATE(COUNTROWS('banking_operations_20000'), 'banking_operations_20000'[SLA_Met] = "Yes"),
    [Total Requests]
)

Escalation % =
DIVIDE(
    CALCULATE(COUNTROWS('banking_operations_20000'), 'banking_operations_20000'[Escalated] = "Yes"),
    [Total Requests]
)

Verification Success % =
DIVIDE(
    CALCULATE(COUNTROWS('banking_operations_20000'), 'banking_operations_20000'[Verification_Status] = "Passed"),
    [Total Requests]
)

Complaint % =
DIVIDE(
    CALCULATE(COUNTROWS('banking_operations_20000'), 'banking_operations_20000'[Complaint] = "Yes"),
    [Total Requests]
)

Customer Satisfaction = AVERAGE('banking_operations_20000'[Customer_Satisfaction])

High Risk Cases =
CALCULATE(COUNTROWS('banking_operations_20000'), 'banking_operations_20000'[Risk_Level] = "High")
```
