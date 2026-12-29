"""Simulated subscription customers who signed up in 2024-2025; observed up to 31 Dec 2025."""
import numpy as np, pandas as pd
r=np.random.default_rng(7); n=5000
cohort=r.integers(0,24,n); plan=r.choice(["Basic","Standard","Premium"],n,p=[.5,.32,.18])
billing=r.choice(["Monthly","Annual"],n,p=[.7,.3]); onboard=r.random(n)<.6; tickets=r.poisson(.8,n)
haz=.045*np.select([plan=="Basic",plan=="Standard"],[1.35,1.0],.65)*np.where(billing=="Monthly",1.5,.5)*np.where(onboard,.75,1.45)*(1+.18*tickets)
tenure=[];churn=[];reason=[]
for k in range(n):
    obs=24-cohort[k]; t=obs; c=0
    for mth in range(1,obs+1):
        if r.random()<min(haz[k]*(2.0 if mth<=3 else 1.0),.9): t,c=mth,1; break
    tenure.append(t); churn.append(c)
    p=np.array([.30,.20,.20,.15,.15]); 
    if tickets[k]>=2: p=np.array([.2,.15,.45,.1,.1])
    elif not onboard[k]: p=np.array([.22,.43,.12,.1,.13])
    reason.append(r.choice(["Price","Not using product","Poor support","Competitor","Other"],p=p) if c else "")
m=pd.date_range("2024-01-01",periods=24,freq="MS")
pd.DataFrame({"customer_id":[f"C{k:05d}" for k in range(n)],"signup_month":m[cohort].strftime("%Y-%m"),"plan":plan,"billing":billing,
 "completed_onboarding":np.where(onboard,"Yes","No"),"support_tickets":tickets,"monthly_fee":pd.Series(plan).map({"Basic":299,"Standard":599,"Premium":999}),
 "tenure_months":tenure,"churned":churn,"churn_reason":reason}).to_csv("customers.csv",index=False)
