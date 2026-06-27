# Banking Operations Performance & Process Improvement Report

## Executive Summary

The bank processed 20,000 operational requests across Phone Banking, Internet Banking, Mobile App, and Branch Support between January and June 2026.
Average handling time was 18.92 minutes, average resolution time was 30.84 hours, and SLA performance was 81.05%.
The highest handling-time team was Fraud Operations, while the largest SLA pressure came from Mortgage Document Verification.

## KPI Snapshot

| KPI | Value |
|---|---:|
| Total Requests | 20000 |
| Avg Handling Minutes | 18.92 |
| Avg Resolution Hours | 30.84 |
| Sla Percent | 81.05 |
| Escalation Percent | 12.72 |
| Complaint Percent | 6.28 |
| Verification Success Percent | 84.71 |
| Avg Customer Satisfaction | 4.3 |
| High Risk Percent | 8.93 |
| Top Request Type | Online Banking Access |
| Highest Aht Team | Fraud Operations |
| Highest Sla Breach Request | Mortgage Document Verification |

## Team Performance

| Team | Requests | Avg_Handling_Min | Avg_Resolution_Hours | SLA_Percent | Escalation_Percent | CSAT |
| --- | --- | --- | --- | --- | --- | --- |
| Cards Operations | 2974 | 21.76 | 36.05 | 85.21 | 9.18 | 4.35 |
| Compliance Review | 3324 | 33.19 | 59.92 | 69.8 | 23.95 | 3.69 |
| Customer Care | 4359 | 15.3 | 23.12 | 85.87 | 8.65 | 4.53 |
| Fraud Operations | 731 | 43.17 | 103.33 | 63.2 | 28.32 | 3.24 |
| Internet Banking Support | 4449 | 9.86 | 5.43 | 84.94 | 9.44 | 4.59 |
| Loans Operations | 1113 | 15.66 | 30.74 | 85.98 | 9.52 | 4.55 |
| Mortgage Operations | 797 | 33.26 | 86.36 | 62.74 | 20.2 | 3.49 |
| Phone Banking Tier 1 | 2253 | 7.66 | 3.09 | 85.04 | 9.1 | 4.6 |

## Request Type Performance

| Request_Type | Requests | Avg_Handling_Min | Avg_Resolution_Hours | SLA_Percent | Verification_Fail_Percent | Complaint_Percent |
| --- | --- | --- | --- | --- | --- | --- |
| Online Banking Access | 2375 | 9.29 | 4.24 | 84.17 | 6.78 | 5.73 |
| Password Reset | 2320 | 6.83 | 2.1 | 85.86 | 6.81 | 4.91 |
| Balance / Statement Query | 2169 | 8.49 | 4.16 | 85.66 | 7.33 | 4.52 |
| Payment Failure | 1884 | 16.99 | 12.38 | 85.83 | 6.74 | 6.58 |
| Account Update | 1690 | 17.36 | 29.24 | 80.47 | 17.22 | 5.98 |
| Mortgage Document Verification | 1559 | 35.71 | 84.7 | 63.44 | 16.36 | 10.84 |
| Fraud Investigation | 1494 | 45.05 | 100.68 | 64.32 | 17.6 | 10.84 |
| Card Dispute | 1422 | 21.52 | 37.74 | 84.74 | 6.26 | 4.15 |
| Loan Status Update | 1190 | 16.6 | 35.82 | 86.3 | 6.55 | 4.87 |
| Direct Debit Amendment | 1014 | 13.59 | 24.73 | 84.81 | 7.69 | 5.92 |
| Chargeback Request | 972 | 26.07 | 62.27 | 84.16 | 6.69 | 4.84 |
| Credit Limit Change | 674 | 19.53 | 28.98 | 80.42 | 6.23 | 5.93 |
| Vulnerable Customer Support | 636 | 34.89 | 15.76 | 78.3 | 19.5 | 7.55 |
| Savings Account Closure | 601 | 21.4 | 43.61 | 80.7 | 6.16 | 6.66 |

## Root Cause Analysis

Problem: High escalation and SLA misses in verification-heavy requests.

1. Why are cases escalated? Because agents cannot complete verification or resolve exceptions within the SLA window.
2. Why is verification incomplete? Because uploaded documents are missing, mismatched, expired, or unclear.
3. Why are documents wrong? Because the portal and phone scripts do not explain acceptable evidence at the point of upload.
4. Why is the queue delayed? Because specialist teams receive cases after initial failure instead of through an early triage path.
5. Why does the customer complain? Because they receive limited proactive updates while the case waits for review.

Recommendation: redesign the verification journey with document pre-checks, clear upload guidance, proactive status messaging, and specialist routing for high-risk or mortgage cases.

## Process Improvement Recommendations

| Area | Current | Recommendation | Expected Impact |
|---|---|---|---|
| Identity verification | Average handling time is 18.9 minutes; failed verification cases average 22.3 minutes. | Introduce automated identity verification with document pre-checks, biometric match, and real-time exception routing. | Reduce average handling time from 18 to 13 minutes for verification-heavy journeys; improve verification success by 4-6 percentage points. |
| Mortgage operations | Mortgage verification SLA breach rate is 36.6%. | Create a dedicated mortgage documentation queue with same-day completeness checks and specialist ownership. | Cut breach rate by 25-35% and reduce rework from missing or incorrect documents. |
| Fraud investigations | Fraud investigation average resolution time is 4.2 days. | Prioritize fraud work by risk score, transaction value, vulnerability flag, and verification outcome. | Reduce high-risk case ageing and improve regulatory defensibility of investigation order. |
| Digital servicing | Password/access requests represent 4,695 cases, many suitable for straight-through processing. | Automate password reset, online access unlock, and status notifications with assisted fallback. | Remove 1,500-2,000 low-complexity contacts from agent queues over six months. |
| Phone demand | Phone Banking carries 9,344 requests and has a 6.3% complaint rate. | Improve IVR intent capture, proactive SMS updates, and digital containment for repeat query types. | Lower avoidable call volume and shift simple servicing to lower-cost channels. |

## Dashboard Design

Executive Dashboard: Total Requests, Avg Resolution Time, SLA %, Escalation %, Customer Satisfaction, Verification Success %, top request drivers, SLA trend.

Operations Dashboard: Daily workload, monthly trends, queue carryover proxy, peak hours, team handling time, request mix.

Risk Dashboard: Failed verification, high-risk customers, fraud cases, compliance breaches, KYC / AML risk drivers.

Customer Dashboard: Complaint types, channel usage, product usage, satisfaction by channel and request type.

## Implementation Roadmap

0-30 days: confirm process owners, validate breach definitions, implement daily queue huddles, and publish queue dashboards.

31-60 days: pilot automated verification for online banking and mortgage document intake.

61-90 days: roll out specialist queues, proactive notifications, and fraud prioritization rules.

## Appendix: SQL and Python Assets

The `/SQL` folder contains 20 analysis scripts. The `/Python` folder contains reproducible Pandas, NumPy, and Matplotlib analysis. The `/Dashboard` folder contains a Streamlit dashboard prototype.

## Appendix Detail 1: Analyst Notes

Operational interpretation should focus on customer intent, queue ownership, avoidable rework, and risk controls rather than chart volume alone.
For each process, compare demand, handling time, resolution time, escalation rate, verification status, complaints, and SLA outcomes before recommending automation.

## Appendix Detail 2: Analyst Notes

Operational interpretation should focus on customer intent, queue ownership, avoidable rework, and risk controls rather than chart volume alone.
For each process, compare demand, handling time, resolution time, escalation rate, verification status, complaints, and SLA outcomes before recommending automation.

## Appendix Detail 3: Analyst Notes

Operational interpretation should focus on customer intent, queue ownership, avoidable rework, and risk controls rather than chart volume alone.
For each process, compare demand, handling time, resolution time, escalation rate, verification status, complaints, and SLA outcomes before recommending automation.

## Appendix Detail 4: Analyst Notes

Operational interpretation should focus on customer intent, queue ownership, avoidable rework, and risk controls rather than chart volume alone.
For each process, compare demand, handling time, resolution time, escalation rate, verification status, complaints, and SLA outcomes before recommending automation.

## Appendix Detail 5: Analyst Notes

Operational interpretation should focus on customer intent, queue ownership, avoidable rework, and risk controls rather than chart volume alone.
For each process, compare demand, handling time, resolution time, escalation rate, verification status, complaints, and SLA outcomes before recommending automation.

## Appendix Detail 6: Analyst Notes

Operational interpretation should focus on customer intent, queue ownership, avoidable rework, and risk controls rather than chart volume alone.
For each process, compare demand, handling time, resolution time, escalation rate, verification status, complaints, and SLA outcomes before recommending automation.

## Appendix Detail 7: Analyst Notes

Operational interpretation should focus on customer intent, queue ownership, avoidable rework, and risk controls rather than chart volume alone.
For each process, compare demand, handling time, resolution time, escalation rate, verification status, complaints, and SLA outcomes before recommending automation.

## Appendix Detail 8: Analyst Notes

Operational interpretation should focus on customer intent, queue ownership, avoidable rework, and risk controls rather than chart volume alone.
For each process, compare demand, handling time, resolution time, escalation rate, verification status, complaints, and SLA outcomes before recommending automation.

## Appendix Detail 9: Analyst Notes

Operational interpretation should focus on customer intent, queue ownership, avoidable rework, and risk controls rather than chart volume alone.
For each process, compare demand, handling time, resolution time, escalation rate, verification status, complaints, and SLA outcomes before recommending automation.

## Appendix Detail 10: Analyst Notes

Operational interpretation should focus on customer intent, queue ownership, avoidable rework, and risk controls rather than chart volume alone.
For each process, compare demand, handling time, resolution time, escalation rate, verification status, complaints, and SLA outcomes before recommending automation.

## Appendix Detail 11: Analyst Notes

Operational interpretation should focus on customer intent, queue ownership, avoidable rework, and risk controls rather than chart volume alone.
For each process, compare demand, handling time, resolution time, escalation rate, verification status, complaints, and SLA outcomes before recommending automation.

## Appendix Detail 12: Analyst Notes

Operational interpretation should focus on customer intent, queue ownership, avoidable rework, and risk controls rather than chart volume alone.
For each process, compare demand, handling time, resolution time, escalation rate, verification status, complaints, and SLA outcomes before recommending automation.
