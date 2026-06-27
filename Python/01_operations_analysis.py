import os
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
