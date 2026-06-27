# Banking Operations Performance & Process Improvement Portfolio

This project analyzes six months of realistic retail banking operations data from Phone Banking, Internet Banking, Mobile App, and Branch Support.

## Business Problem

Management wants to identify why customers contact the bank, which teams have the longest handling time, which requests miss SLAs, where operational bottlenecks occur, which processes should be automated, and how customer experience can improve.

## Dataset

- Rows: 20,000
- Main file: `Data/banking_operations_20000.csv`
- SQLite database: `Data/banking_operations.db`
- Excel version: `Data/banking_operations_20000.xlsx`

Columns include `Customer_ID`, `Request_Type`, `Channel`, `Team`, `Date`, `Handling_Time_Minutes`, `Resolution_Time_Hours`, `Escalated`, `SLA_Met`, `Verification_Status`, `Complaint`, `Risk_Level`, and `Product`.

## Key KPIs

- Average handling time: 18.92 minutes
- Average resolution time: 30.84 hours
- SLA met: 81.05%
- Escalation rate: 12.72%
- Verification success: 84.71%
- Customer satisfaction: 4.3 / 5

## Project Structure

- `SQL/`: 20 SQL scripts for operational analysis
- `Python/`: Pandas, NumPy, and Matplotlib analysis assets
- `Dashboard/`: Streamlit dashboard prototype
- `PowerBI/`: Power BI page blueprint and DAX measures
- `Presentation/`: management presentation
- `Report/`: long-form management report
- `outputs/`: generated KPI tables and charts

## Dashboard Visuals

### Executive Dashboard

![Executive Dashboard](outputs/dashboard_executive.png)

### Operations Dashboard

![Operations Dashboard](outputs/dashboard_operations.png)

### Risk Dashboard

![Risk Dashboard](outputs/dashboard_risk.png)

### Customer Dashboard

![Customer Dashboard](outputs/dashboard_customer.png)

## Analysis Output Visuals

### Average Handling Time by Team

![Average Handling Time by Team](outputs/avg_handling_by_team.png)

### Monthly Workload and SLA

![Monthly Workload and SLA](outputs/monthly_workload_sla.png)

### High-Risk Cases

![High-Risk Cases](outputs/high_risk_cases.png)

## Output Inventory

### Data Outputs

- `Data/banking_operations_20000.csv`: main 20,000-row operations dataset
- `Data/banking_operations_20000.xlsx`: Excel version for spreadsheet analysis
- `Data/banking_operations.db`: SQLite database for SQL analysis

### Summary Tables

- `outputs/metrics_summary.csv`
- `outputs/team_performance.csv`
- `outputs/request_type_performance.csv`
- `outputs/monthly_trends.csv`
- `outputs/channel_product_usage.csv`
- `outputs/risk_dashboard.csv`

### Visual Outputs

- `outputs/dashboard_executive.png`
- `outputs/dashboard_operations.png`
- `outputs/dashboard_risk.png`
- `outputs/dashboard_customer.png`
- `outputs/avg_handling_by_team.png`
- `outputs/monthly_workload_sla.png`
- `outputs/high_risk_cases.png`

### Business Deliverables

- `Report/25_page_management_report.docx`
- `Report/25_page_management_report.md`
- `Presentation/banking_operations_management_presentation.pptx`
- `PowerBI/PowerBI_measures.md`
- `PowerBI/dashboard_blueprint.md`
- `Dashboard/streamlit_app.py`

## Run

```bash
python3 create_portfolio_project.py
python3 Python/01_operations_analysis.py
python3 Python/02_dashboard_visuals.py
streamlit run Dashboard/streamlit_app.py
```

## Main Recommendations

1. Automate identity verification and document pre-checks.
2. Create a dedicated mortgage operations queue.
3. Prioritize fraud cases by risk score and transaction value.
4. Deflect low-complexity password and online access requests to straight-through digital journeys.
5. Improve IVR intent capture and proactive customer notifications.
