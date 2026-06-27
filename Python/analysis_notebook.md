# Banking Operations Analysis Notebook

This markdown notebook mirrors the analysis script and can be copied into Jupyter.

```python
import pandas as pd
df = pd.read_csv('../Data/banking_operations_20000.csv', parse_dates=['Date'])
```

## Core KPIs

```python
total_requests = len(df)
avg_resolution = df['Resolution_Time_Hours'].mean()
sla_pct = df['SLA_Met'].eq('Yes').mean() * 100
escalation_pct = df['Escalated'].eq('Yes').mean() * 100
verification_success = df['Verification_Status'].eq('Passed').mean() * 100
```

## Team Performance

```python
df.groupby('Team').agg(
    requests=('Request_ID', 'count'),
    avg_handling=('Handling_Time_Minutes', 'mean'),
    avg_resolution=('Resolution_Time_Hours', 'mean'),
    sla_pct=('SLA_Met', lambda s: s.eq('Yes').mean() * 100),
    escalation_pct=('Escalated', lambda s: s.eq('Yes').mean() * 100)
).round(2)
```

## Improvement Opportunity Sizing

```python
automation_candidates = df.groupby('Request_Type').agg(
    requests=('Request_ID', 'count'),
    avg_handling=('Handling_Time_Minutes', 'mean'),
    escalation_pct=('Escalated', lambda s: s.eq('Yes').mean() * 100)
).query('requests >= 500 and escalation_pct < 20')
```
