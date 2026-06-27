from pathlib import Path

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
