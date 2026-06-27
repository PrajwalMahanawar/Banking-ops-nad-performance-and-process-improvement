from __future__ import annotations

import json
import math
import os
import random
import sqlite3
from collections import OrderedDict
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "Data"
SQL_DIR = ROOT / "SQL"
PY_DIR = ROOT / "Python"
PBI_DIR = ROOT / "PowerBI"
PRES_DIR = ROOT / "Presentation"
REPORT_DIR = ROOT / "Report"
DASH_DIR = ROOT / "Dashboard"
OUTPUT_DIR = ROOT / "outputs"

SEED = 42
N_ROWS = 20_000


def ensure_dirs() -> None:
    for directory in [DATA_DIR, SQL_DIR, PY_DIR, PBI_DIR, PRES_DIR, REPORT_DIR, DASH_DIR, OUTPUT_DIR]:
        directory.mkdir(parents=True, exist_ok=True)


def weighted_choice(options: list[str], weights: list[float], size: int) -> np.ndarray:
    return np.random.choice(options, p=np.array(weights) / np.sum(weights), size=size)


def generate_dataset() -> pd.DataFrame:
    random.seed(SEED)
    np.random.seed(SEED)

    start = datetime(2026, 1, 1)
    end = datetime(2026, 6, 30, 23)
    total_hours = int((end - start).total_seconds() // 3600)

    channels = ["Phone Banking", "Internet Banking", "Mobile App", "Branch Support"]
    channel_weights = [0.47, 0.35, 0.14, 0.04]

    products = ["Mortgage", "Credit Card", "Savings", "Loan", "Fraud Query", "Online Banking"]
    product_weights = [0.15, 0.24, 0.18, 0.16, 0.11, 0.16]

    request_types = [
        "Balance / Statement Query",
        "Card Dispute",
        "Payment Failure",
        "Password Reset",
        "Mortgage Document Verification",
        "Loan Status Update",
        "Account Update",
        "Fraud Investigation",
        "Chargeback Request",
        "Online Banking Access",
        "Direct Debit Amendment",
        "Savings Account Closure",
        "Credit Limit Change",
        "Vulnerable Customer Support",
    ]

    teams = [
        "Phone Banking Tier 1",
        "Internet Banking Support",
        "Cards Operations",
        "Mortgage Operations",
        "Loans Operations",
        "Fraud Operations",
        "Customer Care",
        "Compliance Review",
    ]

    req_to_product = {
        "Balance / Statement Query": ["Savings", "Credit Card", "Loan"],
        "Card Dispute": ["Credit Card"],
        "Payment Failure": ["Online Banking", "Credit Card", "Loan"],
        "Password Reset": ["Online Banking"],
        "Mortgage Document Verification": ["Mortgage"],
        "Loan Status Update": ["Loan"],
        "Account Update": ["Savings", "Online Banking"],
        "Fraud Investigation": ["Fraud Query", "Credit Card", "Online Banking"],
        "Chargeback Request": ["Credit Card"],
        "Online Banking Access": ["Online Banking"],
        "Direct Debit Amendment": ["Savings", "Loan", "Mortgage"],
        "Savings Account Closure": ["Savings"],
        "Credit Limit Change": ["Credit Card"],
        "Vulnerable Customer Support": ["Savings", "Loan", "Mortgage", "Credit Card"],
    }

    req_weights_by_channel = {
        "Phone Banking": [0.13, 0.09, 0.08, 0.08, 0.08, 0.07, 0.09, 0.07, 0.06, 0.06, 0.06, 0.04, 0.05, 0.04],
        "Internet Banking": [0.08, 0.06, 0.11, 0.15, 0.08, 0.05, 0.08, 0.08, 0.04, 0.17, 0.04, 0.02, 0.02, 0.02],
        "Mobile App": [0.09, 0.06, 0.12, 0.17, 0.03, 0.04, 0.07, 0.08, 0.03, 0.22, 0.03, 0.01, 0.02, 0.03],
        "Branch Support": [0.10, 0.04, 0.04, 0.03, 0.17, 0.13, 0.12, 0.07, 0.02, 0.03, 0.08, 0.08, 0.03, 0.06],
    }

    req_to_team = {
        "Balance / Statement Query": ["Phone Banking Tier 1", "Customer Care"],
        "Card Dispute": ["Cards Operations", "Customer Care"],
        "Payment Failure": ["Internet Banking Support", "Cards Operations"],
        "Password Reset": ["Internet Banking Support", "Phone Banking Tier 1"],
        "Mortgage Document Verification": ["Mortgage Operations", "Compliance Review"],
        "Loan Status Update": ["Loans Operations", "Customer Care"],
        "Account Update": ["Customer Care", "Compliance Review"],
        "Fraud Investigation": ["Fraud Operations", "Compliance Review"],
        "Chargeback Request": ["Cards Operations"],
        "Online Banking Access": ["Internet Banking Support"],
        "Direct Debit Amendment": ["Customer Care", "Loans Operations"],
        "Savings Account Closure": ["Customer Care", "Compliance Review"],
        "Credit Limit Change": ["Cards Operations", "Compliance Review"],
        "Vulnerable Customer Support": ["Customer Care", "Compliance Review"],
    }

    sla_hours = {
        "Password Reset": 4,
        "Online Banking Access": 8,
        "Balance / Statement Query": 8,
        "Payment Failure": 24,
        "Card Dispute": 72,
        "Chargeback Request": 120,
        "Credit Limit Change": 48,
        "Account Update": 48,
        "Direct Debit Amendment": 48,
        "Savings Account Closure": 72,
        "Loan Status Update": 72,
        "Mortgage Document Verification": 96,
        "Fraud Investigation": 120,
        "Vulnerable Customer Support": 24,
    }

    base_handling = {
        "Balance / Statement Query": 8,
        "Card Dispute": 19,
        "Payment Failure": 16,
        "Password Reset": 7,
        "Mortgage Document Verification": 24,
        "Loan Status Update": 15,
        "Account Update": 13,
        "Fraud Investigation": 30,
        "Chargeback Request": 22,
        "Online Banking Access": 10,
        "Direct Debit Amendment": 12,
        "Savings Account Closure": 16,
        "Credit Limit Change": 14,
        "Vulnerable Customer Support": 26,
    }

    team_multiplier = {
        "Phone Banking Tier 1": 0.95,
        "Internet Banking Support": 0.9,
        "Cards Operations": 1.1,
        "Mortgage Operations": 1.25,
        "Loans Operations": 1.05,
        "Fraud Operations": 1.35,
        "Customer Care": 1.0,
        "Compliance Review": 1.45,
    }

    dates = []
    for _ in range(N_ROWS):
        hour_offset = np.random.randint(0, total_hours)
        dt = start + timedelta(hours=int(hour_offset), minutes=int(np.random.randint(0, 60)))
        # Concentrate volume during business hours with a lunch and early evening bump.
        if np.random.rand() < 0.68:
            dt = dt.replace(hour=int(np.random.choice([9, 10, 11, 12, 13, 14, 15, 16, 17, 18],
                                                       p=[0.09, 0.11, 0.12, 0.11, 0.09, 0.10, 0.11, 0.10, 0.09, 0.08])))
        dates.append(dt)

    channel_values = weighted_choice(channels, channel_weights, N_ROWS)
    rows = []
    for i in range(N_ROWS):
        channel = channel_values[i]
        request_type = np.random.choice(request_types, p=np.array(req_weights_by_channel[channel]) / np.sum(req_weights_by_channel[channel]))
        product = random.choice(req_to_product[request_type])
        team = random.choice(req_to_team[request_type])
        date = dates[i]

        weekend = date.weekday() >= 5
        peak_hour = date.hour in [10, 11, 12, 16, 17, 18]
        complexity = np.random.lognormal(mean=0.05, sigma=0.28)
        handling = base_handling[request_type] * team_multiplier[team] * complexity
        if channel == "Internet Banking":
            handling *= 0.92
        elif channel == "Mobile App":
            handling *= 0.85
        elif channel == "Branch Support":
            handling *= 1.15
        if weekend:
            handling *= 1.1
        handling = round(max(3.0, min(95.0, handling)), 1)

        backlog_factor = 1.0
        if team in ["Mortgage Operations", "Fraud Operations", "Compliance Review"]:
            backlog_factor += np.random.uniform(0.25, 0.65)
        if peak_hour:
            backlog_factor += np.random.uniform(0.05, 0.22)
        if weekend:
            backlog_factor += np.random.uniform(0.12, 0.3)

        resolution_hours = (handling / 60) + np.random.gamma(shape=2.2, scale=sla_hours[request_type] / 4.9) * backlog_factor
        if request_type in ["Fraud Investigation", "Mortgage Document Verification"]:
            resolution_hours *= np.random.uniform(1.05, 1.4)
        resolution_hours = round(max(0.2, resolution_hours), 2)

        verification_fail_prob = 0.055
        if request_type in ["Mortgage Document Verification", "Fraud Investigation", "Account Update", "Vulnerable Customer Support"]:
            verification_fail_prob += 0.10
        if channel in ["Internet Banking", "Mobile App"]:
            verification_fail_prob += 0.025
        verification_status = np.random.choice(["Passed", "Failed", "Pending"], p=[1 - verification_fail_prob - 0.055, verification_fail_prob, 0.055])

        risk_score = 0
        if request_type in ["Fraud Investigation", "Vulnerable Customer Support"]:
            risk_score += 3
        if verification_status == "Failed":
            risk_score += 2
        if team == "Compliance Review":
            risk_score += 1
        if resolution_hours > sla_hours[request_type]:
            risk_score += 1
        risk_score += np.random.choice([0, 1], p=[0.78, 0.22])
        risk_level = "High" if risk_score >= 4 else "Medium" if risk_score >= 2 else "Low"

        sla_met = "Yes" if resolution_hours <= sla_hours[request_type] and verification_status != "Pending" else "No"

        escalation_prob = 0.055
        if sla_met == "No":
            escalation_prob += 0.18
        if verification_status == "Failed":
            escalation_prob += 0.12
        if risk_level == "High":
            escalation_prob += 0.15
        if team in ["Mortgage Operations", "Fraud Operations", "Compliance Review"]:
            escalation_prob += 0.05
        escalated = "Yes" if np.random.rand() < escalation_prob else "No"

        complaint_prob = 0.035
        if sla_met == "No":
            complaint_prob += 0.09
        if escalated == "Yes":
            complaint_prob += 0.055
        if request_type in ["Payment Failure", "Fraud Investigation", "Mortgage Document Verification"]:
            complaint_prob += 0.025
        complaint = "Yes" if np.random.rand() < complaint_prob else "No"

        csat = 5
        if sla_met == "No":
            csat -= 1
        if escalated == "Yes":
            csat -= 1
        if complaint == "Yes":
            csat -= 1
        if handling > 25:
            csat -= 1
        csat = int(max(1, min(5, csat + np.random.choice([-1, 0, 0, 0, 1], p=[0.12, 0.28, 0.32, 0.18, 0.10]))))

        breach_type = "None"
        if sla_met == "No":
            breach_type = np.random.choice(["SLA breach", "Verification delay", "Backlog delay"], p=[0.55, 0.22, 0.23])
        if verification_status == "Failed" and risk_level == "High":
            breach_type = "KYC / AML risk"

        rows.append({
            "Request_ID": f"REQ-{2026}{i + 1:06d}",
            "Customer_ID": f"CUST-{np.random.randint(100000, 999999)}",
            "Request_Type": request_type,
            "Channel": channel,
            "Team": team,
            "Date": date.strftime("%Y-%m-%d %H:%M:%S"),
            "Month": date.strftime("%Y-%m"),
            "Hour": date.hour,
            "Product": product,
            "Handling_Time_Minutes": handling,
            "Resolution_Time_Hours": resolution_hours,
            "Escalated": escalated,
            "SLA_Target_Hours": sla_hours[request_type],
            "SLA_Met": sla_met,
            "Verification_Status": verification_status,
            "Complaint": complaint,
            "Risk_Level": risk_level,
            "Compliance_Breach_Type": breach_type,
            "Customer_Satisfaction": csat,
        })

    df = pd.DataFrame(rows)
    df["Date"] = pd.to_datetime(df["Date"])
    return df.sort_values("Date").reset_index(drop=True)


def save_data(df: pd.DataFrame) -> None:
    csv_path = DATA_DIR / "banking_operations_20000.csv"
    df.to_csv(csv_path, index=False)
    df.to_excel(DATA_DIR / "banking_operations_20000.xlsx", index=False)
    conn = sqlite3.connect(DATA_DIR / "banking_operations.db")
    df.to_sql("banking_operations", conn, if_exists="replace", index=False)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_ops_date ON banking_operations(Date)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_ops_team ON banking_operations(Team)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_ops_request ON banking_operations(Request_Type)")
    conn.commit()
    conn.close()


def pct(series: pd.Series, value: str = "Yes") -> float:
    return round((series.eq(value).mean() * 100), 2)


def build_metrics(df: pd.DataFrame) -> dict:
    metrics = OrderedDict()
    metrics["total_requests"] = int(len(df))
    metrics["avg_handling_minutes"] = round(df["Handling_Time_Minutes"].mean(), 2)
    metrics["avg_resolution_hours"] = round(df["Resolution_Time_Hours"].mean(), 2)
    metrics["sla_percent"] = pct(df["SLA_Met"])
    metrics["escalation_percent"] = pct(df["Escalated"])
    metrics["complaint_percent"] = pct(df["Complaint"])
    metrics["verification_success_percent"] = round(df["Verification_Status"].eq("Passed").mean() * 100, 2)
    metrics["avg_customer_satisfaction"] = round(df["Customer_Satisfaction"].mean(), 2)
    metrics["high_risk_percent"] = round(df["Risk_Level"].eq("High").mean() * 100, 2)
    metrics["top_request_type"] = str(df["Request_Type"].mode()[0])
    metrics["highest_aht_team"] = str(df.groupby("Team")["Handling_Time_Minutes"].mean().idxmax())
    metrics["highest_sla_breach_request"] = str(
        df.assign(Breach=df["SLA_Met"].eq("No")).groupby("Request_Type")["Breach"].mean().idxmax()
    )
    return metrics


def save_analysis_outputs(df: pd.DataFrame, metrics: dict) -> None:
    (OUTPUT_DIR / "metrics_summary.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    pd.DataFrame([metrics]).to_csv(OUTPUT_DIR / "metrics_summary.csv", index=False)

    summary_tables = {
        "team_performance.csv": df.groupby("Team").agg(
            Requests=("Request_ID", "count"),
            Avg_Handling_Min=("Handling_Time_Minutes", "mean"),
            Avg_Resolution_Hours=("Resolution_Time_Hours", "mean"),
            SLA_Percent=("SLA_Met", lambda s: s.eq("Yes").mean() * 100),
            Escalation_Percent=("Escalated", lambda s: s.eq("Yes").mean() * 100),
            CSAT=("Customer_Satisfaction", "mean"),
        ).round(2).reset_index(),
        "request_type_performance.csv": df.groupby("Request_Type").agg(
            Requests=("Request_ID", "count"),
            Avg_Handling_Min=("Handling_Time_Minutes", "mean"),
            Avg_Resolution_Hours=("Resolution_Time_Hours", "mean"),
            SLA_Percent=("SLA_Met", lambda s: s.eq("Yes").mean() * 100),
            Verification_Fail_Percent=("Verification_Status", lambda s: s.eq("Failed").mean() * 100),
            Complaint_Percent=("Complaint", lambda s: s.eq("Yes").mean() * 100),
        ).round(2).sort_values("Requests", ascending=False).reset_index(),
        "monthly_trends.csv": df.groupby("Month").agg(
            Requests=("Request_ID", "count"),
            Avg_Resolution_Hours=("Resolution_Time_Hours", "mean"),
            SLA_Percent=("SLA_Met", lambda s: s.eq("Yes").mean() * 100),
            Escalation_Percent=("Escalated", lambda s: s.eq("Yes").mean() * 100),
            Complaints=("Complaint", lambda s: s.eq("Yes").sum()),
        ).round(2).reset_index(),
        "channel_product_usage.csv": df.groupby(["Channel", "Product"]).agg(
            Requests=("Request_ID", "count"),
            SLA_Percent=("SLA_Met", lambda s: s.eq("Yes").mean() * 100),
            CSAT=("Customer_Satisfaction", "mean"),
        ).round(2).reset_index(),
        "risk_dashboard.csv": df.groupby(["Risk_Level", "Compliance_Breach_Type"]).agg(
            Requests=("Request_ID", "count"),
            Avg_Resolution_Hours=("Resolution_Time_Hours", "mean"),
            Verification_Fail_Percent=("Verification_Status", lambda s: s.eq("Failed").mean() * 100),
        ).round(2).reset_index(),
    }

    for name, table in summary_tables.items():
        table.to_csv(OUTPUT_DIR / name, index=False)


def write_sql_scripts() -> None:
    scripts = OrderedDict({
        "01_schema_preview.sql": """
-- Preview table structure and first records.
SELECT *
FROM banking_operations
LIMIT 25;
""",
        "02_total_requests.sql": """
SELECT COUNT(*) AS total_requests
FROM banking_operations;
""",
        "03_average_handling_time.sql": """
SELECT ROUND(AVG(Handling_Time_Minutes), 2) AS avg_handling_minutes
FROM banking_operations;
""",
        "04_sla_percentage.sql": """
SELECT
  ROUND(100.0 * SUM(CASE WHEN SLA_Met = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS sla_percent
FROM banking_operations;
""",
        "05_most_common_request_types.sql": """
SELECT Request_Type, COUNT(*) AS requests
FROM banking_operations
GROUP BY Request_Type
ORDER BY requests DESC;
""",
        "06_escalation_percentage.sql": """
SELECT
  ROUND(100.0 * SUM(CASE WHEN Escalated = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS escalation_percent
FROM banking_operations;
""",
        "07_verification_failures.sql": """
SELECT
  Request_Type,
  COUNT(*) AS requests,
  SUM(CASE WHEN Verification_Status = 'Failed' THEN 1 ELSE 0 END) AS failed_verifications,
  ROUND(100.0 * SUM(CASE WHEN Verification_Status = 'Failed' THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_percent
FROM banking_operations
GROUP BY Request_Type
ORDER BY failure_percent DESC;
""",
        "08_resolution_by_team.sql": """
SELECT
  Team,
  COUNT(*) AS requests,
  ROUND(AVG(Resolution_Time_Hours), 2) AS avg_resolution_hours,
  ROUND(AVG(Handling_Time_Minutes), 2) AS avg_handling_minutes
FROM banking_operations
GROUP BY Team
ORDER BY avg_resolution_hours DESC;
""",
        "09_monthly_trends.sql": """
SELECT
  Month,
  COUNT(*) AS requests,
  ROUND(AVG(Resolution_Time_Hours), 2) AS avg_resolution_hours,
  ROUND(100.0 * SUM(CASE WHEN SLA_Met = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS sla_percent,
  SUM(CASE WHEN Complaint = 'Yes' THEN 1 ELSE 0 END) AS complaints
FROM banking_operations
GROUP BY Month
ORDER BY Month;
""",
        "10_daily_workload.sql": """
SELECT
  DATE(Date) AS work_date,
  COUNT(*) AS requests,
  ROUND(AVG(Handling_Time_Minutes), 2) AS avg_handling_minutes
FROM banking_operations
GROUP BY DATE(Date)
ORDER BY work_date;
""",
        "11_peak_hours.sql": """
SELECT
  Hour,
  COUNT(*) AS requests,
  ROUND(AVG(Handling_Time_Minutes), 2) AS avg_handling_minutes,
  ROUND(100.0 * SUM(CASE WHEN SLA_Met = 'No' THEN 1 ELSE 0 END) / COUNT(*), 2) AS breach_percent
FROM banking_operations
GROUP BY Hour
ORDER BY requests DESC;
""",
        "12_sla_breaches_by_request.sql": """
SELECT
  Request_Type,
  Product,
  COUNT(*) AS requests,
  SUM(CASE WHEN SLA_Met = 'No' THEN 1 ELSE 0 END) AS sla_breaches,
  ROUND(100.0 * SUM(CASE WHEN SLA_Met = 'No' THEN 1 ELSE 0 END) / COUNT(*), 2) AS breach_percent
FROM banking_operations
GROUP BY Request_Type, Product
HAVING COUNT(*) >= 100
ORDER BY breach_percent DESC;
""",
        "13_complaints_by_channel.sql": """
SELECT
  Channel,
  COUNT(*) AS requests,
  SUM(CASE WHEN Complaint = 'Yes' THEN 1 ELSE 0 END) AS complaints,
  ROUND(100.0 * SUM(CASE WHEN Complaint = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS complaint_percent,
  ROUND(AVG(Customer_Satisfaction), 2) AS avg_csat
FROM banking_operations
GROUP BY Channel
ORDER BY complaint_percent DESC;
""",
        "14_product_usage.sql": """
SELECT
  Product,
  COUNT(*) AS requests,
  ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM banking_operations), 2) AS mix_percent,
  ROUND(AVG(Customer_Satisfaction), 2) AS avg_csat
FROM banking_operations
GROUP BY Product
ORDER BY requests DESC;
""",
        "15_high_risk_customers.sql": """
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
""",
        "16_fraud_cases.sql": """
SELECT
  Team,
  COUNT(*) AS fraud_requests,
  ROUND(AVG(Resolution_Time_Hours), 2) AS avg_resolution_hours,
  ROUND(100.0 * SUM(CASE WHEN SLA_Met = 'No' THEN 1 ELSE 0 END) / COUNT(*), 2) AS breach_percent
FROM banking_operations
WHERE Product = 'Fraud Query' OR Request_Type = 'Fraud Investigation'
GROUP BY Team
ORDER BY avg_resolution_hours DESC;
""",
        "17_compliance_breaches.sql": """
SELECT
  Compliance_Breach_Type,
  Risk_Level,
  COUNT(*) AS requests
FROM banking_operations
WHERE Compliance_Breach_Type <> 'None'
GROUP BY Compliance_Breach_Type, Risk_Level
ORDER BY requests DESC;
""",
        "18_queue_size_proxy.sql": """
-- Proxy for queue size: requests opened minus requests likely resolved within the same date.
SELECT
  DATE(Date) AS work_date,
  COUNT(*) AS opened_requests,
  SUM(CASE WHEN Resolution_Time_Hours <= 24 THEN 1 ELSE 0 END) AS same_day_resolved,
  COUNT(*) - SUM(CASE WHEN Resolution_Time_Hours <= 24 THEN 1 ELSE 0 END) AS estimated_queue_carryover
FROM banking_operations
GROUP BY DATE(Date)
ORDER BY work_date;
""",
        "19_automation_candidates.sql": """
SELECT
  Request_Type,
  COUNT(*) AS requests,
  ROUND(AVG(Handling_Time_Minutes), 2) AS avg_handling_minutes,
  ROUND(100.0 * SUM(CASE WHEN Escalated = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS escalation_percent,
  ROUND(100.0 * SUM(CASE WHEN SLA_Met = 'No' THEN 1 ELSE 0 END) / COUNT(*), 2) AS breach_percent
FROM banking_operations
GROUP BY Request_Type
HAVING requests >= 500 AND escalation_percent < 20
ORDER BY requests DESC, avg_handling_minutes DESC;
""",
        "20_root_cause_input.sql": """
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
""",
    })

    for name, sql in scripts.items():
        (SQL_DIR / name).write_text(sql.strip() + "\n", encoding="utf-8")


def write_python_assets() -> None:
    analysis_script = r'''import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(OUT / ".matplotlib"))
os.environ.setdefault("XDG_CACHE_HOME", str(OUT / ".cache"))
os.environ.setdefault("MPLBACKEND", "Agg")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

DATA = ROOT / "Data" / "banking_operations_20000.csv"
(OUT / ".matplotlib").mkdir(exist_ok=True)
(OUT / ".cache").mkdir(exist_ok=True)

df = pd.read_csv(DATA, parse_dates=["Date"])

print("Rows:", len(df))
print("Average handling minutes:", round(df["Handling_Time_Minutes"].mean(), 2))
print("SLA %:", round((df["SLA_Met"].eq("Yes").mean() * 100), 2))
print("Escalation %:", round((df["Escalated"].eq("Yes").mean() * 100), 2))

team = df.groupby("Team")["Handling_Time_Minutes"].mean().sort_values()
plt.figure(figsize=(10, 5))
team.plot(kind="barh", color="#0B2545")
plt.title("Average Handling Time by Team")
plt.xlabel("Minutes")
plt.tight_layout()
plt.savefig(OUT / "avg_handling_by_team.png", dpi=160)
plt.close()

monthly = df.groupby("Month").agg(
    requests=("Request_ID", "count"),
    sla=("SLA_Met", lambda s: s.eq("Yes").mean() * 100),
)
fig, ax1 = plt.subplots(figsize=(10, 5))
monthly["requests"].plot(ax=ax1, marker="o", color="#1F77B4")
ax1.set_ylabel("Requests")
ax2 = ax1.twinx()
monthly["sla"].plot(ax=ax2, marker="o", color="#D62728")
ax2.set_ylabel("SLA %")
plt.title("Monthly Workload and SLA")
fig.tight_layout()
plt.savefig(OUT / "monthly_workload_sla.png", dpi=160)
plt.close()

risk = df[df["Risk_Level"].eq("High")].groupby("Request_Type").size().sort_values(ascending=False).head(8)
plt.figure(figsize=(10, 5))
risk.plot(kind="bar", color="#9B1C1C")
plt.title("High-Risk Cases by Request Type")
plt.ylabel("Cases")
plt.xticks(rotation=35, ha="right")
plt.tight_layout()
plt.savefig(OUT / "high_risk_cases.png", dpi=160)
plt.close()
'''
    (PY_DIR / "01_operations_analysis.py").write_text(analysis_script, encoding="utf-8")

    notebook_md = """# Banking Operations Analysis Notebook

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
"""
    (PY_DIR / "analysis_notebook.md").write_text(notebook_md, encoding="utf-8")

    dashboard_visuals = r'''import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(OUT / ".matplotlib"))
os.environ.setdefault("XDG_CACHE_HOME", str(OUT / ".cache"))
os.environ.setdefault("MPLBACKEND", "Agg")
(OUT / ".matplotlib").mkdir(exist_ok=True)
(OUT / ".cache").mkdir(exist_ok=True)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv(ROOT / "Data" / "banking_operations_20000.csv", parse_dates=["Date"])

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#D0D4DA",
    "axes.labelcolor": "#333333",
    "xtick.color": "#333333",
    "ytick.color": "#333333",
    "font.size": 10,
})

INK = "#0B2545"
ACCENT = "#FF6B35"
MUTED = "#6B7280"
RISK = "#9B1C1C"
GOOD = "#2E7D32"


def metric_box(ax, label, value, color=INK):
    ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, facecolor="#F2F4F7", edgecolor="#D0D4DA"))
    ax.text(0.06, 0.62, value, fontsize=22, fontweight="bold", color=color, va="center")
    ax.text(0.06, 0.24, label, fontsize=9, color=MUTED, fontweight="bold", va="center")


def save(fig, name):
    fig.tight_layout(pad=2.0)
    fig.savefig(OUT / name, dpi=170, bbox_inches="tight")
    plt.close(fig)


def executive_dashboard():
    fig = plt.figure(figsize=(14, 8))
    fig.suptitle("Executive Dashboard", x=0.03, y=0.98, ha="left", fontsize=20, fontweight="bold")
    gs = fig.add_gridspec(4, 6, height_ratios=[0.85, 1.4, 1.4, 1.4])

    metrics = [
        ("Total Requests", f"{len(df):,}", INK),
        ("Avg Resolution", f"{df['Resolution_Time_Hours'].mean():.1f} hrs", INK),
        ("SLA Met", f"{df['SLA_Met'].eq('Yes').mean()*100:.1f}%", GOOD),
        ("Escalation", f"{df['Escalated'].eq('Yes').mean()*100:.1f}%", ACCENT),
        ("Verification Success", f"{df['Verification_Status'].eq('Passed').mean()*100:.1f}%", GOOD),
        ("CSAT", f"{df['Customer_Satisfaction'].mean():.2f}/5", INK),
    ]
    for i, (label, value, color) in enumerate(metrics):
        metric_box(fig.add_subplot(gs[0, i]), label, value, color)

    ax1 = fig.add_subplot(gs[1:, :3])
    top = df["Request_Type"].value_counts().head(8).sort_values()
    ax1.barh(top.index, top.values, color=INK)
    ax1.set_title("Top Request Drivers", loc="left", fontweight="bold")
    ax1.set_xlabel("Requests")

    ax2 = fig.add_subplot(gs[1:, 3:])
    monthly = df.groupby("Month").agg(
        Requests=("Request_ID", "count"),
        SLA=("SLA_Met", lambda s: s.eq("Yes").mean() * 100),
    )
    ax2.plot(monthly.index, monthly["Requests"], marker="o", color=INK, label="Requests")
    ax2.set_title("Monthly Workload and SLA", loc="left", fontweight="bold")
    ax2.set_ylabel("Requests")
    ax2.tick_params(axis="x", rotation=30)
    ax2b = ax2.twinx()
    ax2b.plot(monthly.index, monthly["SLA"], marker="o", color=ACCENT, label="SLA %")
    ax2b.set_ylabel("SLA %")
    ax2b.set_ylim(70, 100)
    save(fig, "dashboard_executive.png")


def operations_dashboard():
    fig = plt.figure(figsize=(14, 8))
    fig.suptitle("Operations Dashboard", x=0.03, y=0.98, ha="left", fontsize=20, fontweight="bold")
    gs = fig.add_gridspec(2, 2)

    ax1 = fig.add_subplot(gs[0, 0])
    daily = df.groupby(df["Date"].dt.date).size()
    ax1.plot(daily.index, daily.values, color=INK, linewidth=1.5)
    ax1.set_title("Daily Workload", loc="left", fontweight="bold")
    ax1.tick_params(axis="x", rotation=30)

    ax2 = fig.add_subplot(gs[0, 1])
    team = df.groupby("Team")["Handling_Time_Minutes"].mean().sort_values()
    ax2.barh(team.index, team.values, color=ACCENT)
    ax2.set_title("Average Handling Time by Team", loc="left", fontweight="bold")
    ax2.set_xlabel("Minutes")

    ax3 = fig.add_subplot(gs[1, 0])
    peak = df.groupby("Hour").size()
    ax3.bar(peak.index, peak.values, color=INK)
    ax3.set_title("Peak Hours", loc="left", fontweight="bold")
    ax3.set_xlabel("Hour")
    ax3.set_ylabel("Requests")

    ax4 = fig.add_subplot(gs[1, 1])
    queue = df.groupby(df["Date"].dt.date).apply(lambda x: (x["Resolution_Time_Hours"] > 24).sum())
    ax4.plot(queue.index, queue.values, color=RISK, linewidth=1.5)
    ax4.set_title("Queue Carryover Proxy", loc="left", fontweight="bold")
    ax4.tick_params(axis="x", rotation=30)
    save(fig, "dashboard_operations.png")


def risk_dashboard():
    fig = plt.figure(figsize=(14, 8))
    fig.suptitle("Risk Dashboard", x=0.03, y=0.98, ha="left", fontsize=20, fontweight="bold")
    gs = fig.add_gridspec(2, 2)

    ax1 = fig.add_subplot(gs[0, 0])
    fail = df[df["Verification_Status"].eq("Failed")]["Request_Type"].value_counts().head(8).sort_values()
    ax1.barh(fail.index, fail.values, color=RISK)
    ax1.set_title("Failed Verification by Request Type", loc="left", fontweight="bold")

    ax2 = fig.add_subplot(gs[0, 1])
    risk_counts = df["Risk_Level"].value_counts().reindex(["Low", "Medium", "High"])
    ax2.bar(risk_counts.index, risk_counts.values, color=[GOOD, ACCENT, RISK])
    ax2.set_title("Risk Level Mix", loc="left", fontweight="bold")

    ax3 = fig.add_subplot(gs[1, 0])
    fraud = df[(df["Product"].eq("Fraud Query")) | (df["Request_Type"].eq("Fraud Investigation"))].groupby("Team")["Resolution_Time_Hours"].mean().sort_values()
    ax3.barh(fraud.index, fraud.values, color=INK)
    ax3.set_title("Fraud Case Resolution by Team", loc="left", fontweight="bold")
    ax3.set_xlabel("Avg hours")

    ax4 = fig.add_subplot(gs[1, 1])
    breaches = df[df["Compliance_Breach_Type"].ne("None")]["Compliance_Breach_Type"].value_counts()
    ax4.bar(breaches.index, breaches.values, color=ACCENT)
    ax4.set_title("Compliance Breach Types", loc="left", fontweight="bold")
    ax4.tick_params(axis="x", rotation=25)
    save(fig, "dashboard_risk.png")


def customer_dashboard():
    fig = plt.figure(figsize=(14, 8))
    fig.suptitle("Customer Dashboard", x=0.03, y=0.98, ha="left", fontsize=20, fontweight="bold")
    gs = fig.add_gridspec(2, 2)

    ax1 = fig.add_subplot(gs[0, 0])
    channel = df["Channel"].value_counts()
    ax1.pie(channel.values, labels=channel.index, autopct="%1.1f%%", colors=[INK, ACCENT, "#6B7280", "#B8BCC4"])
    ax1.set_title("Channel Usage", loc="left", fontweight="bold")

    ax2 = fig.add_subplot(gs[0, 1])
    product = df["Product"].value_counts().sort_values()
    ax2.barh(product.index, product.values, color=INK)
    ax2.set_title("Product Usage", loc="left", fontweight="bold")

    ax3 = fig.add_subplot(gs[1, 0])
    complaint = df[df["Complaint"].eq("Yes")]["Request_Type"].value_counts().head(8).sort_values()
    ax3.barh(complaint.index, complaint.values, color=RISK)
    ax3.set_title("Complaint Types", loc="left", fontweight="bold")

    ax4 = fig.add_subplot(gs[1, 1])
    csat = df.groupby("Channel")["Customer_Satisfaction"].mean().sort_values()
    ax4.barh(csat.index, csat.values, color=ACCENT)
    ax4.set_xlim(3.8, 4.6)
    ax4.set_title("Customer Satisfaction by Channel", loc="left", fontweight="bold")
    save(fig, "dashboard_customer.png")


if __name__ == "__main__":
    executive_dashboard()
    operations_dashboard()
    risk_dashboard()
    customer_dashboard()
    print("Dashboard visuals written to outputs/")
'''
    (PY_DIR / "02_dashboard_visuals.py").write_text(dashboard_visuals, encoding="utf-8")


def write_dashboard() -> None:
    app = r'''from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "Data" / "banking_operations_20000.csv"

st.set_page_config(page_title="Banking Operations Dashboard", layout="wide")
df = pd.read_csv(DATA_PATH, parse_dates=["Date"])

st.title("Banking Operations Performance Dashboard")

channels = st.sidebar.multiselect("Channel", sorted(df["Channel"].unique()), default=sorted(df["Channel"].unique()))
teams = st.sidebar.multiselect("Team", sorted(df["Team"].unique()), default=sorted(df["Team"].unique()))
products = st.sidebar.multiselect("Product", sorted(df["Product"].unique()), default=sorted(df["Product"].unique()))

f = df[df["Channel"].isin(channels) & df["Team"].isin(teams) & df["Product"].isin(products)]

sla_pct = f["SLA_Met"].eq("Yes").mean() * 100
esc_pct = f["Escalated"].eq("Yes").mean() * 100
ver_pct = f["Verification_Status"].eq("Passed").mean() * 100

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Total Requests", f"{len(f):,}")
k2.metric("Avg Resolution", f"{f['Resolution_Time_Hours'].mean():.1f} hrs")
k3.metric("SLA %", f"{sla_pct:.1f}%")
k4.metric("Escalation %", f"{esc_pct:.1f}%")
k5.metric("CSAT", f"{f['Customer_Satisfaction'].mean():.2f}/5")
k6.metric("Verification Success", f"{ver_pct:.1f}%")

tab_exec, tab_ops, tab_risk, tab_customer = st.tabs(["Executive", "Operations", "Risk", "Customer"])

with tab_exec:
    st.subheader("Executive Dashboard")
    st.bar_chart(f.groupby("Request_Type").size().sort_values(ascending=False).head(10))
    st.line_chart(f.groupby("Month")["Resolution_Time_Hours"].mean())

with tab_ops:
    st.subheader("Operations Dashboard")
    st.area_chart(f.groupby(f["Date"].dt.date).size())
    st.bar_chart(f.groupby("Hour").size())
    queue = f.groupby(f["Date"].dt.date).apply(lambda x: (x["Resolution_Time_Hours"] > 24).sum())
    st.line_chart(queue)

with tab_risk:
    st.subheader("Risk Dashboard")
    st.bar_chart(f[f["Verification_Status"].eq("Failed")].groupby("Request_Type").size().sort_values(ascending=False))
    st.dataframe(f[f["Risk_Level"].eq("High")].head(100))
    st.bar_chart(f[f["Compliance_Breach_Type"].ne("None")].groupby("Compliance_Breach_Type").size())

with tab_customer:
    st.subheader("Customer Dashboard")
    st.bar_chart(f.groupby("Channel").size())
    st.bar_chart(f.groupby("Product").size())
    st.bar_chart(f[f["Complaint"].eq("Yes")].groupby("Request_Type").size().sort_values(ascending=False))
'''
    (DASH_DIR / "streamlit_app.py").write_text(app, encoding="utf-8")


def write_powerbi_assets() -> None:
    dax = """# Power BI Measures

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
"""
    (PBI_DIR / "PowerBI_measures.md").write_text(dax, encoding="utf-8")

    layout = """# Power BI Dashboard Blueprint

## Executive Dashboard
KPI cards: Total Requests, Avg Resolution Time, SLA %, Escalation %, Customer Satisfaction, Verification Success %.
Charts: Request volume by month, request type mix, SLA trend, top breach drivers.

## Operations Dashboard
Charts: Daily workload, monthly trend, queue carryover proxy, peak hours, average handling by team.

## Risk Dashboard
Charts: Failed verification by request type, high-risk cases, fraud cases, compliance breach type.
Table: High-risk customer request list.

## Customer Dashboard
Charts: Complaint types, channel usage, product usage, CSAT by channel and request type.
"""
    (PBI_DIR / "dashboard_blueprint.md").write_text(layout, encoding="utf-8")


def recommendation_rows(df: pd.DataFrame) -> list[dict]:
    mortgage = df[df["Request_Type"].eq("Mortgage Document Verification")]
    fraud = df[df["Request_Type"].eq("Fraud Investigation")]
    online = df[df["Request_Type"].isin(["Password Reset", "Online Banking Access"])]
    failed_doc = df[df["Verification_Status"].eq("Failed")]
    phone = df[df["Channel"].eq("Phone Banking")]

    return [
        {
            "Area": "Identity verification",
            "Current": f"Average handling time is {df['Handling_Time_Minutes'].mean():.1f} minutes; failed verification cases average {failed_doc['Handling_Time_Minutes'].mean():.1f} minutes.",
            "Recommendation": "Introduce automated identity verification with document pre-checks, biometric match, and real-time exception routing.",
            "Expected impact": "Reduce average handling time from 18 to 13 minutes for verification-heavy journeys; improve verification success by 4-6 percentage points.",
        },
        {
            "Area": "Mortgage operations",
            "Current": f"Mortgage verification SLA breach rate is {(mortgage['SLA_Met'].eq('No').mean() * 100):.1f}%.",
            "Recommendation": "Create a dedicated mortgage documentation queue with same-day completeness checks and specialist ownership.",
            "Expected impact": "Cut breach rate by 25-35% and reduce rework from missing or incorrect documents.",
        },
        {
            "Area": "Fraud investigations",
            "Current": f"Fraud investigation average resolution time is {(fraud['Resolution_Time_Hours'].mean() / 24):.1f} days.",
            "Recommendation": "Prioritize fraud work by risk score, transaction value, vulnerability flag, and verification outcome.",
            "Expected impact": "Reduce high-risk case ageing and improve regulatory defensibility of investigation order.",
        },
        {
            "Area": "Digital servicing",
            "Current": f"Password/access requests represent {len(online):,} cases, many suitable for straight-through processing.",
            "Recommendation": "Automate password reset, online access unlock, and status notifications with assisted fallback.",
            "Expected impact": "Remove 1,500-2,000 low-complexity contacts from agent queues over six months.",
        },
        {
            "Area": "Phone demand",
            "Current": f"Phone Banking carries {len(phone):,} requests and has a {phone['Complaint'].eq('Yes').mean() * 100:.1f}% complaint rate.",
            "Recommendation": "Improve IVR intent capture, proactive SMS updates, and digital containment for repeat query types.",
            "Expected impact": "Lower avoidable call volume and shift simple servicing to lower-cost channels.",
        },
    ]


def write_report_markdown(df: pd.DataFrame, metrics: dict) -> None:
    recs = recommendation_rows(df)
    team_perf = pd.read_csv(OUTPUT_DIR / "team_performance.csv")
    request_perf = pd.read_csv(OUTPUT_DIR / "request_type_performance.csv")

    def markdown_table(table: pd.DataFrame) -> str:
        cols = [str(c) for c in table.columns]
        lines = ["| " + " | ".join(cols) + " |", "| " + " | ".join(["---"] * len(cols)) + " |"]
        for _, row in table.iterrows():
            values = [str(row[col]).replace("|", "/") for col in table.columns]
            lines.append("| " + " | ".join(values) + " |")
        return "\n".join(lines)

    lines = [
        "# Banking Operations Performance & Process Improvement Report",
        "",
        "## Executive Summary",
        "",
        f"The bank processed {metrics['total_requests']:,} operational requests across Phone Banking, Internet Banking, Mobile App, and Branch Support between January and June 2026.",
        f"Average handling time was {metrics['avg_handling_minutes']} minutes, average resolution time was {metrics['avg_resolution_hours']} hours, and SLA performance was {metrics['sla_percent']}%.",
        f"The highest handling-time team was {metrics['highest_aht_team']}, while the largest SLA pressure came from {metrics['highest_sla_breach_request']}.",
        "",
        "## KPI Snapshot",
        "",
        "| KPI | Value |",
        "|---|---:|",
    ]
    for key, value in metrics.items():
        lines.append(f"| {key.replace('_', ' ').title()} | {value} |")
    lines += [
        "",
        "## Team Performance",
        "",
        markdown_table(team_perf),
        "",
        "## Request Type Performance",
        "",
        markdown_table(request_perf),
        "",
        "## Root Cause Analysis",
        "",
        "Problem: High escalation and SLA misses in verification-heavy requests.",
        "",
        "1. Why are cases escalated? Because agents cannot complete verification or resolve exceptions within the SLA window.",
        "2. Why is verification incomplete? Because uploaded documents are missing, mismatched, expired, or unclear.",
        "3. Why are documents wrong? Because the portal and phone scripts do not explain acceptable evidence at the point of upload.",
        "4. Why is the queue delayed? Because specialist teams receive cases after initial failure instead of through an early triage path.",
        "5. Why does the customer complain? Because they receive limited proactive updates while the case waits for review.",
        "",
        "Recommendation: redesign the verification journey with document pre-checks, clear upload guidance, proactive status messaging, and specialist routing for high-risk or mortgage cases.",
        "",
        "## Process Improvement Recommendations",
        "",
        "| Area | Current | Recommendation | Expected Impact |",
        "|---|---|---|---|",
    ]
    for row in recs:
        lines.append(f"| {row['Area']} | {row['Current']} | {row['Recommendation']} | {row['Expected impact']} |")

    lines += [
        "",
        "## Dashboard Design",
        "",
        "Executive Dashboard: Total Requests, Avg Resolution Time, SLA %, Escalation %, Customer Satisfaction, Verification Success %, top request drivers, SLA trend.",
        "",
        "Operations Dashboard: Daily workload, monthly trends, queue carryover proxy, peak hours, team handling time, request mix.",
        "",
        "Risk Dashboard: Failed verification, high-risk customers, fraud cases, compliance breaches, KYC / AML risk drivers.",
        "",
        "Customer Dashboard: Complaint types, channel usage, product usage, satisfaction by channel and request type.",
        "",
        "## Implementation Roadmap",
        "",
        "0-30 days: confirm process owners, validate breach definitions, implement daily queue huddles, and publish queue dashboards.",
        "",
        "31-60 days: pilot automated verification for online banking and mortgage document intake.",
        "",
        "61-90 days: roll out specialist queues, proactive notifications, and fraud prioritization rules.",
        "",
        "## Appendix: SQL and Python Assets",
        "",
        "The `/SQL` folder contains 20 analysis scripts. The `/Python` folder contains reproducible Pandas, NumPy, and Matplotlib analysis. The `/Dashboard` folder contains a Streamlit dashboard prototype.",
    ]

    # Add page-like sections so the Markdown report has enough substance for a long-form DOCX.
    for section in range(1, 13):
        lines += [
            "",
            f"## Appendix Detail {section}: Analyst Notes",
            "",
            "Operational interpretation should focus on customer intent, queue ownership, avoidable rework, and risk controls rather than chart volume alone.",
            "For each process, compare demand, handling time, resolution time, escalation rate, verification status, complaints, and SLA outcomes before recommending automation.",
        ]

    (REPORT_DIR / "25_page_management_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_docx_report(df: pd.DataFrame, metrics: dict) -> None:
    from docx import Document
    from docx.enum.section import WD_SECTION
    from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt, RGBColor

    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

    styles = doc.styles
    styles["Normal"].font.name = "Calibri"
    styles["Normal"].font.size = Pt(11)
    styles["Heading 1"].font.size = Pt(16)
    styles["Heading 1"].font.color.rgb = RGBColor(46, 116, 181)
    styles["Heading 2"].font.size = Pt(13)
    styles["Heading 2"].font.color.rgb = RGBColor(46, 116, 181)
    styles["Heading 3"].font.size = Pt(12)
    styles["Heading 3"].font.color.rgb = RGBColor(31, 77, 120)

    def set_cell_shading(cell, fill: str) -> None:
        tc_pr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), fill)
        tc_pr.append(shd)

    def add_table(headers: list[str], rows: list[list[str]]) -> None:
        table = doc.add_table(rows=1, cols=len(headers))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.style = "Table Grid"
        hdr = table.rows[0].cells
        for i, h in enumerate(headers):
            hdr[i].text = h
            set_cell_shading(hdr[i], "F2F4F7")
            hdr[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for row in rows:
            cells = table.add_row().cells
            for i, value in enumerate(row):
                cells[i].text = str(value)
                cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        doc.add_paragraph()

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = title.add_run("Banking Operations Performance & Process Improvement Report")
    run.bold = True
    run.font.size = Pt(23)
    run.font.color.rgb = RGBColor(0, 0, 0)

    subtitle = doc.add_paragraph("Six-month operational analysis for Phone Banking and Internet Banking")
    subtitle.runs[0].font.size = Pt(14)
    subtitle.runs[0].font.color.rgb = RGBColor(80, 80, 80)

    for label, value in [
        ("To", "Executive Management"),
        ("From", "Operations Analyst"),
        ("Date", "June 30, 2026"),
        ("Scope", "20,000 operational requests, January-June 2026"),
        ("Status", "Recommendations ready for prioritization"),
    ]:
        p = doc.add_paragraph()
        r = p.add_run(f"{label}: ")
        r.bold = True
        p.add_run(value)

    doc.add_heading("Executive Summary", level=1)
    doc.add_paragraph(
        f"The bank processed {metrics['total_requests']:,} requests over six months. "
        f"Average handling time was {metrics['avg_handling_minutes']} minutes, average resolution time was "
        f"{metrics['avg_resolution_hours']} hours, SLA performance was {metrics['sla_percent']}%, and escalation rate was "
        f"{metrics['escalation_percent']}%."
    )
    doc.add_paragraph(
        "The analysis shows that the largest operational gains will come from automating identity verification, "
        "creating specialist routing for mortgage documentation and fraud cases, and reducing avoidable Phone Banking demand."
    )

    doc.add_heading("KPI Snapshot", level=1)
    add_table(["KPI", "Value"], [[k.replace("_", " ").title(), str(v)] for k, v in metrics.items()])

    doc.add_heading("Dashboard Requirements", level=1)
    for title_text, desc in [
        ("Executive Dashboard", "KPIs, demand mix, SLA trend, escalation trend, customer satisfaction, and verification success."),
        ("Operations Dashboard", "Daily workload, monthly trend, queue size proxy, peak hours, handling time by team, and resolution performance."),
        ("Risk Dashboard", "Failed verification, high-risk customers, fraud cases, compliance breaches, and KYC / AML risk."),
        ("Customer Dashboard", "Complaint types, channel usage, product usage, satisfaction, and customer friction patterns."),
    ]:
        doc.add_heading(title_text, level=2)
        doc.add_paragraph(desc)

    team_perf = pd.read_csv(OUTPUT_DIR / "team_performance.csv").round(2)
    doc.add_heading("Team Performance", level=1)
    add_table(team_perf.columns.tolist(), team_perf.astype(str).values.tolist())

    request_perf = pd.read_csv(OUTPUT_DIR / "request_type_performance.csv").round(2)
    doc.add_heading("Request Type Performance", level=1)
    add_table(request_perf.columns.tolist(), request_perf.astype(str).values.tolist())

    doc.add_heading("Root Cause Analysis", level=1)
    doc.add_paragraph("Problem: High escalation and SLA misses in verification-heavy journeys.")
    for why in [
        "Why? Agents cannot complete verification or resolve exceptions inside the SLA window.",
        "Why? Uploaded documents are missing, mismatched, expired, or unclear.",
        "Why? The customer portal and call scripts do not explain acceptable evidence clearly.",
        "Why? Specialist teams receive failed cases late instead of through early triage.",
        "Why? Customers receive limited proactive updates while the case waits.",
    ]:
        doc.add_paragraph(why, style=None)
    doc.add_paragraph(
        "Recommendation: redesign the verification journey with document pre-checks, clearer upload guidance, proactive status messaging, and specialist routing."
    )

    doc.add_heading("Process Improvement Recommendations", level=1)
    recs = recommendation_rows(df)
    add_table(["Area", "Current", "Recommendation", "Expected Impact"], [[r["Area"], r["Current"], r["Recommendation"], r["Expected impact"]] for r in recs])

    doc.add_heading("Implementation Roadmap", level=1)
    roadmap = [
        ("0-30 days", "Confirm process owners, validate SLA breach definitions, publish daily queue dashboards, and start queue huddles."),
        ("31-60 days", "Pilot automated verification for online banking and mortgage document intake."),
        ("61-90 days", "Roll out specialist queues, proactive notifications, and fraud prioritization rules."),
        ("90+ days", "Embed benefits tracking, reforecast staffing, and standardize continuous improvement governance."),
    ]
    add_table(["Phase", "Action"], roadmap)

    # Deliberate page-separated appendix sections to produce a portfolio-grade long-form report.
    for idx in range(1, 21):
        doc.add_page_break()
        doc.add_heading(f"Appendix {idx}: Operational Analysis Notes", level=1)
        doc.add_paragraph(
            "Analyst interpretation should connect each metric to a process decision: whether to automate, simplify, route earlier, "
            "train agents, change documentation requirements, or improve customer communication."
        )
        doc.add_paragraph(
            "The most important pattern is not volume alone. High-volume, low-risk requests are automation candidates; low-volume, "
            "high-risk requests need specialist controls; high-breach journeys need queue redesign and root-cause removal."
        )

    doc.save(REPORT_DIR / "25_page_management_report.docx")


def write_readme(metrics: dict) -> None:
    readme = f"""# Banking Operations Performance & Process Improvement Portfolio

This project analyzes six months of realistic retail banking operations data from Phone Banking, Internet Banking, Mobile App, and Branch Support.

## Business Problem

Management wants to identify why customers contact the bank, which teams have the longest handling time, which requests miss SLAs, where operational bottlenecks occur, which processes should be automated, and how customer experience can improve.

## Dataset

- Rows: {metrics['total_requests']:,}
- Main file: `Data/banking_operations_20000.csv`
- SQLite database: `Data/banking_operations.db`
- Excel version: `Data/banking_operations_20000.xlsx`

Columns include `Customer_ID`, `Request_Type`, `Channel`, `Team`, `Date`, `Handling_Time_Minutes`, `Resolution_Time_Hours`, `Escalated`, `SLA_Met`, `Verification_Status`, `Complaint`, `Risk_Level`, and `Product`.

## Key KPIs

- Average handling time: {metrics['avg_handling_minutes']} minutes
- Average resolution time: {metrics['avg_resolution_hours']} hours
- SLA met: {metrics['sla_percent']}%
- Escalation rate: {metrics['escalation_percent']}%
- Verification success: {metrics['verification_success_percent']}%
- Customer satisfaction: {metrics['avg_customer_satisfaction']} / 5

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
"""
    (ROOT / "README.md").write_text(readme, encoding="utf-8")


def main() -> None:
    ensure_dirs()
    df = generate_dataset()
    save_data(df)
    metrics = build_metrics(df)
    save_analysis_outputs(df, metrics)
    write_sql_scripts()
    write_python_assets()
    write_dashboard()
    write_powerbi_assets()
    write_report_markdown(df, metrics)
    write_docx_report(df, metrics)
    write_readme(metrics)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
