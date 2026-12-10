"""Reusable analytics pipeline for RouteWise."""
from pathlib import Path
import pandas as pd
import numpy as np

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "orders.csv"
REPORT_DIR = Path(__file__).resolve().parents[1] / "reports"

REQUIRED_COLUMNS = {
    "order_id", "customer_id", "order_timestamp", "city", "acquisition_channel",
    "customer_segment", "vehicle_type", "distance_km", "order_value",
    "discount_amount", "order_status", "gmv", "platform_revenue",
    "fulfillment_cost", "acquisition_cost"
}

def load_data(path=DATA_PATH):
    df = pd.read_csv(path, parse_dates=["order_timestamp"])
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    return df

def validate_data(df):
    """Return a compact data-quality report; raises for critical failures."""
    checks = {
        "row_count": int(len(df)),
        "duplicate_order_ids": int(df["order_id"].duplicated().sum()),
        "null_order_ids": int(df["order_id"].isna().sum()),
        "invalid_status_rows": int((~df["order_status"].isin(["Completed","Cancelled","Abandoned"])).sum()),
        "negative_distance_rows": int((df["distance_km"] < 0).sum()),
        "negative_gmv_rows": int((df["gmv"] < 0).sum()),
    }
    if checks["duplicate_order_ids"] or checks["null_order_ids"] or checks["invalid_status_rows"]:
        raise ValueError(f"Critical data quality issue: {checks}")
    return checks

def build_kpis(df):
    total = len(df)
    completed = int((df.order_status == "Completed").sum())
    gmv = float(df.gmv.sum())
    revenue = float(df.platform_revenue.sum())
    fulfillment = float(df.fulfillment_cost.sum())
    spend = float(df.acquisition_cost.sum())
    return {
        "total_orders": total,
        "completed_orders": completed,
        "completion_rate": completed / total if total else 0,
        "gmv": gmv,
        "platform_revenue": revenue,
        "fulfillment_cost": fulfillment,
        "contribution": revenue - fulfillment,
        "acquisition_spend": spend,
        "revenue_after_acquisition_spend": revenue - spend,
    }

def channel_performance(df):
    out = df.groupby("acquisition_channel").agg(
        orders=("order_id","count"),
        completed_orders=("order_status",lambda s:(s=="Completed").sum()),
        gmv=("gmv","sum"),
        platform_revenue=("platform_revenue","sum"),
        acquisition_spend=("acquisition_cost","sum")
    ).reset_index()
    out["conversion_rate"] = np.where(out.orders > 0, out.completed_orders/out.orders, 0)
    out["revenue_after_acq_spend"] = out.platform_revenue-out.acquisition_spend
    return out.sort_values("conversion_rate", ascending=False)

def city_performance(df):
    out = df.groupby("city").agg(
        orders=("order_id","count"),
        completed_orders=("order_status",lambda s:(s=="Completed").sum()),
        platform_revenue=("platform_revenue","sum"),
        fulfillment_cost=("fulfillment_cost","sum"),
        gmv=("gmv","sum")
    ).reset_index()
    out["completion_rate"] = np.where(out.orders > 0, out.completed_orders/out.orders, 0)
    out["contribution"] = out.platform_revenue-out.fulfillment_cost
    return out.sort_values("contribution", ascending=False)

def monthly_trends(df):
    work = df.assign(month=df.order_timestamp.dt.to_period("M").astype(str))
    out = work.groupby("month").agg(
        orders=("order_id","count"),
        completed_orders=("order_status",lambda s:(s=="Completed").sum()),
        gmv=("gmv","sum"),
        platform_revenue=("platform_revenue","sum"),
        fulfillment_cost=("fulfillment_cost","sum")
    ).reset_index()
    out["completion_rate"] = out.completed_orders/out.orders
    out["contribution"] = out.platform_revenue-out.fulfillment_cost
    out["gmv_mom_growth"] = out.gmv.pct_change()
    return out

def cohort_retention(df):
    work = df[["customer_id","order_timestamp"]].copy()
    work["active_month"] = work.order_timestamp.dt.to_period("M")
    active = work.drop_duplicates(["customer_id","active_month"])
    first = active.groupby("customer_id").active_month.min().rename("cohort_month")
    active = active.join(first, on="customer_id")
    active["month_number"] = (
        (active.active_month.dt.year-active.cohort_month.dt.year)*12
        + active.active_month.dt.month-active.cohort_month.dt.month
    )
    sizes = first.value_counts().rename("cohort_size")
    result = active.groupby(["cohort_month","month_number"]).customer_id.nunique().rename("active_customers").reset_index()
    result["cohort_size"] = result.cohort_month.map(sizes)
    result["retention_rate"] = result.active_customers/result.cohort_size
    result["cohort_month"] = result.cohort_month.astype(str)
    return result

def run_pipeline():
    df = load_data()
    quality = validate_data(df)
    REPORT_DIR.mkdir(exist_ok=True)
    channel_performance(df).to_csv(REPORT_DIR/"channel_performance.csv",index=False)
    city_performance(df).to_csv(REPORT_DIR/"city_performance.csv",index=False)
    monthly_trends(df).to_csv(REPORT_DIR/"monthly_kpis.csv",index=False)
    cohort_retention(df).to_csv(REPORT_DIR/"cohort_retention.csv",index=False)
    (REPORT_DIR/"data_quality.json").write_text(__import__("json").dumps(quality,indent=2))
    print("Pipeline complete:", build_kpis(df))
    print("Data quality:", quality)

if __name__ == "__main__":
    run_pipeline()
