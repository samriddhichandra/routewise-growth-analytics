import pandas as pd
from src.analysis import build_kpis, validate_data, channel_performance, cohort_retention

def sample():
    return pd.DataFrame({
        "order_id":[1,2,3], "customer_id":[10,10,11],
        "order_timestamp":pd.to_datetime(["2026-01-02","2026-02-02","2026-01-03"]),
        "city":["Bengaluru"]*3, "acquisition_channel":["Organic","Referral","Paid Search"],
        "customer_segment":["SMB"]*3,"vehicle_type":["Tempo"]*3,"distance_km":[3,4,5],
        "order_value":[100,120,150],"discount_amount":[0,0,10],
        "order_status":["Completed","Abandoned","Completed"],"gmv":[100,0,140],
        "platform_revenue":[18,0,25.2],"fulfillment_cost":[30,0,35],
        "acquisition_cost":[0,18,72]
    })

def test_kpis():
    k=build_kpis(sample())
    assert k["total_orders"]==3
    assert k["completed_orders"]==2
    assert round(k["completion_rate"],3)==0.667

def test_quality():
    assert validate_data(sample())["duplicate_order_ids"]==0

def test_channel_conversion_exists():
    result=channel_performance(sample())
    assert "conversion_rate" in result.columns
    assert len(result)==3

def test_cohort_retention_baseline():
    result=cohort_retention(sample())
    jan=result[(result.cohort_month=="2026-01")&(result.month_number==0)]
    assert not jan.empty
    assert (jan.retention_rate==1).all()
