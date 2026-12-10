"""Reproducibly generate the synthetic RouteWise orders dataset."""
from pathlib import Path
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def generate(n=12000, seed=42):
    rng=np.random.default_rng(seed)
    start=datetime(2026,1,1)
    days=rng.integers(0,270,n)
    ts=[start+timedelta(days=int(d),hours=int(rng.integers(6,23)),minutes=int(rng.integers(0,60))) for d in days]
    city=rng.choice(["Bengaluru","Hyderabad","Mumbai","Pune","Delhi"],n,p=[.34,.18,.20,.14,.14])
    channel=rng.choice(["Organic","Paid Search","Referral","Social","Partnership"],n,p=[.34,.25,.18,.13,.10])
    segment=rng.choice(["SMB","Individual","Enterprise"],n,p=[.48,.43,.09])
    vehicle=rng.choice(["Two-wheeler","Mini-truck","Tempo"],n,p=[.42,.38,.20])
    distance=np.round(np.clip(rng.gamma(2.2,4.2,n),1,45),1)
    fare=55+distance*rng.uniform(10,17,n)
    fare*=rng.choice([1.0,1.1,1.25,1.5],n,p=[.65,.20,.12,.03])
    p=np.where(channel=="Referral",.79,np.where(channel=="Paid Search",.66,.72))
    p+=np.where(segment=="Enterprise",.08,0)-np.where(city=="Mumbai",.04,0)
    completed=rng.random(n)<np.clip(p,.45,.92)
    cancelled=(~completed)&(rng.random(n)<.40)
    status=np.where(completed,"Completed",np.where(cancelled,"Cancelled","Abandoned"))
    discount=np.where(channel=="Paid Search",rng.choice([0,20,40,60],n,p=[.45,.25,.2,.1]),rng.choice([0,10,20],n,p=[.7,.2,.1]))
    discount=np.minimum(discount,fare*.35)
    gmv=np.where(completed,fare-discount,0).round(2)
    rate=np.where(segment=="Enterprise",.13,.18)
    revenue=(gmv*rate).round(2)
    cost=np.where(completed,(distance*5.2+rng.normal(22,5,n)).clip(12),0).round(2)
    acq=np.array([{"Organic":0,"Paid Search":72,"Referral":18,"Social":48,"Partnership":25}[x] for x in channel])
    out=pd.DataFrame({"order_id":np.arange(500001,500001+n),"customer_id":rng.integers(10001,10001+int(n*.62),n),
      "order_timestamp":ts,"city":city,"acquisition_channel":channel,"customer_segment":segment,
      "vehicle_type":vehicle,"distance_km":distance,"order_value":fare.round(2),"discount_amount":discount.round(2),
      "order_status":status,"gmv":gmv,"platform_revenue":revenue,"fulfillment_cost":cost,
      "acquisition_cost":acq})
    out["order_date"]=pd.to_datetime(out.order_timestamp).dt.date.astype(str)
    return out.sort_values("order_timestamp").reset_index(drop=True)

if __name__=="__main__":
    target=Path(__file__).resolve().parents[1]/"data"/"orders.csv"
    generate().to_csv(target,index=False)
    print(f"Wrote {target}")
