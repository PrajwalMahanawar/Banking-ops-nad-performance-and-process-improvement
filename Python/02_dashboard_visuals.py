import os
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
