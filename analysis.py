import sys; sys.path.insert(0,".")
from common import *
import numpy as np
d=pd.read_csv("customers.csv")
d["cohort_i"]=(pd.to_datetime(d.signup_month).dt.year-2024)*12+pd.to_datetime(d.signup_month).dt.month-1
d["ticket_group"]=d.support_tickets.clip(upper=2).map({0:"0",1:"1",2:"2+"})
def monthly(x): return x.churned.sum()/x.tenure_months.sum()*100
def seg(c):
    t=pd.DataFrame({k:{"customers":len(x),"churned_%":x.churned.mean()*100,"monthly_churn_%":monthly(x)} for k,x in d.groupby(c)}).T
    t["customers"]=t.customers.astype(int); t.index.name=c; return t
def km(x,H=23):
    s=1;out=[1]
    for k in range(1,H+1):
        risk=(x.tenure_months>=k).sum(); ev=((x.tenure_months==k)&(x.churned==1)).sum()
        s*=1-ev/risk if risk else 1; out.append(s)
    return np.array(out)
# retention at month k: only cohorts observed for at least k months
q=pd.to_datetime(d.signup_month).dt.to_period("Q").astype(str)
C={}
for name,x in d.groupby(q):
    row={}
    for k in [1,3,6,9,12]:
        if 24-x.cohort_i.max()>=k: row[f"M{k}"]=(~((x.churned==1)&(x.tenure_months<=k))).mean()*100
    C[name]=row
C=pd.DataFrame(C).T[["M1","M3","M6","M9","M12"]]; C.index.name="signup_quarter"
S=km(d); plans,bill,onb,tk=seg("plan"),seg("billing"),seg("completed_onboarding"),seg("ticket_group")
reasons=d[d.churned==1].churn_reason.value_counts(normalize=True)*100
early=((d.churned==1)&(d.tenure_months<=3)).sum()/d.churned.sum()*100
ltv=(plans.index.map(d.groupby("plan").monthly_fee.first())/(plans["monthly_churn_%"]/100))
plans["est_lifetime_revenue_rs"]=np.round(ltv.astype(float),0)
fig,a=plt.subplots(2,2,figsize=(15,10))
fig.suptitle(f"Customer Retention (simulated data) | {len(d):,} customers | {d.churned.mean():.1%} churned | {monthly(d):.1f}% monthly churn",fontweight="bold")
for n,x in d.groupby("plan"): a[0,0].step(range(24),km(x)*100,label=n,where="post")
a[0,0].legend(); a[0,0].set_title("Survival by plan (% still subscribed)"); a[0,0].set_xlabel("Months since signup")
a[0,1].imshow(C.values,cmap="Blues",aspect="auto",vmin=0,vmax=100); a[0,1].set_xticks(range(5),C.columns); a[0,1].set_yticks(range(len(C)),C.index); a[0,1].set_title("Cohort retention (%)")
for i in range(len(C)):
    for j in range(5):
        v=C.values[i,j]
        if not np.isnan(v): a[0,1].text(j,i,f"{v:.0f}",ha="center",va="center",color="white" if v>55 else "black")
L=["Monthly","Annual","Onboarded","Not onboarded","0 tickets","1 ticket","2+ tickets"]
V=[bill.loc["Monthly"].iloc[2],bill.loc["Annual"].iloc[2],onb.loc["Yes"].iloc[2],onb.loc["No"].iloc[2],*tk["monthly_churn_%"]]
a[1,0].barh(L[::-1],V[::-1],color=BLUE); a[1,0].set_title("Monthly churn by driver (%)")
a[1,1].barh(reasons.index[::-1],reasons.values[::-1],color=BLUE); a[1,1].set_title("Stated churn reasons (%)")
plt.tight_layout(); plt.savefig("dashboard.png",dpi=130)
med=next((i for i,v in enumerate(S) if v<=.5),None)
open("README.md","w").write(f"""# Customer Retention & Churn Analysis
Future Interns, Data Science & Analytics, Task 2

{NOTE}

![Dashboard](dashboard.png)

## Insights
- {d.churned.mean():.1%} of customers churned during the window; monthly churn is {monthly(d):.1f}%.
- {early:.0f}% of observed churn happens in the first 3 months.
- Median lifetime (Kaplan-Meier): {str(med)+' months' if med else 'more than 23 months'}. 12-month survival: {S[12]:.0%}.
- Monthly billing churns at {bill.loc['Monthly','monthly_churn_%']:.1f}% a month vs {bill.loc['Annual','monthly_churn_%']:.1f}% for annual.
- Skipping onboarding: {onb.loc['No','monthly_churn_%']:.1f}% vs {onb.loc['Yes','monthly_churn_%']:.1f}%.
- 2+ support tickets: {tk.loc['2+','monthly_churn_%']:.1f}% vs {tk.loc['0','monthly_churn_%']:.1f}% with none.
- Top stated reason: {reasons.index[0]} ({reasons.iloc[0]:.0f}%).

These are associations, not proof of cause.

## Recommendations
1. Build a guided first-30-days onboarding with reminders for people who stall.
2. Offer an annual-plan discount after month 1 or 2, and A/B test it.
3. Escalate a customer's second support ticket to a senior agent.
4. Track usage in the first 90 days and contact inactive customers.

## Plans
{table(plans)}

Estimated lifetime revenue = monthly fee / monthly churn rate. It assumes constant churn and ignores costs, so treat it as a rough comparison.

## Cohort retention (%)
{table(C.fillna(-1)).replace('-1.0','-')}

## Run
`python generate_data.py && python analysis.py` (needs pandas, numpy, matplotlib)
""")
