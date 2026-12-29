# Customer Retention & Churn Analysis
Future Interns, Data Science & Analytics, Task 2

**Data note:** this project uses simulated data (`generate_data.py`, fixed random seed). The patterns were built into the simulation, so the findings demonstrate the method and are not facts about a real business.

![Dashboard](dashboard.png)

## Insights
- 57.2% of customers churned during the window; monthly churn is 8.3%.
- 60% of observed churn happens in the first 3 months.
- Median lifetime (Kaplan-Meier): 8 months. 12-month survival: 40%.
- Monthly billing churns at 11.5% a month vs 3.7% for annual.
- Skipping onboarding: 12.4% vs 6.3%.
- 2+ support tickets: 10.4% vs 7.1% with none.
- Top stated reason: Not using product (28%).

These are associations, not proof of cause.

## Recommendations
1. Build a guided first-30-days onboarding with reminders for people who stall.
2. Offer an annual-plan discount after month 1 or 2, and A/B test it.
3. Escalate a customer's second support ticket to a senior agent.
4. Track usage in the first 90 days and contact inactive customers.

## Plans
| plan | customers | churned_% | monthly_churn_% | est_lifetime_revenue_rs |
|---|---|---|---|---|
| Basic | 2,498 | 64.7 | 10.8 | 2,762.0 |
| Premium | 921 | 41.2 | 5.0 | 20,143.0 |
| Standard | 1,581 | 54.8 | 7.2 | 8,301.0 |

Estimated lifetime revenue = monthly fee / monthly churn rate. It assumes constant churn and ignores costs, so treat it as a rough comparison.

## Cohort retention (%)
| signup_quarter | M1 | M3 | M6 | M9 | M12 |
|---|---|---|---|---|---|
| 2024Q1 | 85.6 | 64.0 | 53.6 | 44.0 | 36.7 |
| 2024Q2 | 87.8 | 65.9 | 56.8 | 49.5 | 43.7 |
| 2024Q3 | 86.0 | 65.0 | 54.4 | 43.8 | 38.8 |
| 2024Q4 | 83.9 | 63.3 | 53.8 | 44.9 | 37.5 |
| 2025Q1 | 83.5 | 63.4 | 52.5 | 46.3 | - |
| 2025Q2 | 85.4 | 65.8 | 55.3 | - | - |
| 2025Q3 | 85.9 | 64.2 | - | - | - |
| 2025Q4 | 86.4 | - | - | - | - |

## Run
`python generate_data.py && python analysis.py` (needs pandas, numpy, matplotlib)
