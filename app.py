import streamlit as st
import pandas as pd
import plotly.express as px

from src.analysis import (
    build_kpis,
    channel_performance,
    city_performance,
    cohort_retention,
    load_data,
    monthly_trends,
)


st.set_page_config(page_title="RouteWise | Growth Analytics", layout="wide")
st.markdown(
    """
    <style>
    .stApp { background: #f6f8fb; color: #182230; }
    .block-container { max-width: 1440px; padding-top: 2.25rem; padding-bottom: 3rem; }
    h1 { font-size: 2.15rem !important; font-weight: 700 !important; letter-spacing: -0.035em; }
    h2 { font-size: 1.35rem !important; font-weight: 650 !important; letter-spacing: -0.02em; }
    h3 { font-size: 1.08rem !important; font-weight: 600 !important; }
    [data-testid="stCaptionContainer"] p { color: #667085; font-size: 0.95rem; }
    [data-testid="stSidebar"] { background: #ffffff; border-right: 1px solid #e4e7ec; }
    [data-testid="stMetric"] { background: #ffffff; border: 1px solid #e4e7ec;
        padding: 16px 18px; border-radius: 10px; min-height: 112px; }
    [data-testid="stMetricLabel"] { font-size: 0.84rem; }
    [data-testid="stMetricValue"] { font-size: clamp(1.2rem, 1.8vw, 1.75rem); }
    [data-testid="stPlotlyChart"] { background: #ffffff; border: 1px solid #e4e7ec; border-radius: 10px; padding: 8px; }
    h1, h2, h3 { color: #152b4a; }
    div[data-baseweb="select"] > div { border-radius: 7px; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("RouteWise | Growth Analytics")
st.caption(
    "Last-mile logistics marketplace performance dashboard. "
    "Synthetic educational case study; not affiliated with Porter."
)

df = load_data()
df["order_timestamp"] = pd.to_datetime(df["order_timestamp"])

with st.sidebar:
    st.header("Dashboard filters")
    cities = st.multiselect("City", sorted(df.city.unique()), default=sorted(df.city.unique()))
    channels = st.multiselect(
        "Acquisition channel",
        sorted(df.acquisition_channel.unique()),
        default=sorted(df.acquisition_channel.unique()),
    )
    statuses = st.multiselect(
        "Order status", sorted(df.order_status.unique()), default=sorted(df.order_status.unique())
    )
    min_date, max_date = df.order_timestamp.min().date(), df.order_timestamp.max().date()
    date_range = st.date_input(
        "Order date range", (min_date, max_date), min_value=min_date, max_value=max_date
    )

mask = (
    df.city.isin(cities)
    & df.acquisition_channel.isin(channels)
    & df.order_status.isin(statuses)
)
if len(date_range) == 2:
    start_date, end_date = date_range
    mask &= df.order_timestamp.dt.date.between(start_date, end_date)
filtered = df.loc[mask]

if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

kpis = build_kpis(filtered)
st.subheader("Executive KPI summary")
metrics = st.columns(5)
metrics[0].metric("Orders", f"{kpis['total_orders']:,}")
metrics[1].metric("Completed", f"{kpis['completed_orders']:,}")
metrics[2].metric("Completion rate", f"{kpis['completion_rate']:.1%}")
metrics[3].metric("GMV (INR)", f"₹{kpis['gmv']:,.0f}")
metrics[4].metric("Contribution (INR)", f"₹{kpis['contribution']:,.0f}")

left, right = st.columns(2)
with left:
    st.subheader("Acquisition channel performance")
    channel = channel_performance(filtered)
    fig = px.bar(
        channel,
        x="acquisition_channel",
        y="conversion_rate",
        text=channel.conversion_rate.map(lambda value: f"{value:.1%}"),
        labels={"acquisition_channel": "Channel", "conversion_rate": "Completion rate"},
        title="Request completion rate by channel",
        color_discrete_sequence=["#2864a5"],
    )
    fig.update_yaxes(tickformat=".0%", rangemode="tozero")
    fig.update_layout(plot_bgcolor="white", paper_bgcolor="white", margin=dict(t=55, b=20))
    st.plotly_chart(fig, width="stretch")

with right:
    st.subheader("City unit economics")
    city = city_performance(filtered)
    fig = px.bar(
        city,
        x="city",
        y="contribution",
        color="completion_rate",
        text_auto=".2s",
        labels={
            "city": "City",
            "contribution": "Contribution (INR)",
            "completion_rate": "Completion rate",
        },
        title="Contribution by city",
        color_continuous_scale="Blues",
    )
    fig.update_layout(plot_bgcolor="white", paper_bgcolor="white", margin=dict(t=55, b=20))
    st.plotly_chart(fig, width="stretch")

st.subheader("Monthly performance")
monthly = monthly_trends(filtered)
fig = px.line(
    monthly,
    x="month",
    y=["gmv", "platform_revenue"],
    markers=True,
    labels={"month": "Month", "value": "Amount (INR)", "variable": "Metric"},
    color_discrete_sequence=["#2864a5", "#2a8a75"],
)
fig.update_layout(plot_bgcolor="white", paper_bgcolor="white")
st.plotly_chart(fig, width="stretch")

st.subheader("Customer cohort retention")
cohorts = cohort_retention(filtered)
pivot = cohorts.pivot(
    index="cohort_month", columns="month_number", values="retention_rate"
).sort_index()
pivot.columns = [f"Month {month}" for month in pivot.columns]
st.dataframe(
    pivot.style.format("{:.0%}", na_rep="—").set_properties(**{"text-align": "center"}),
    width="stretch",
)

st.subheader("Filtered order records")
st.dataframe(filtered.head(100), width="stretch", hide_index=True)
st.download_button(
    "Download filtered orders (CSV)",
    filtered.to_csv(index=False).encode("utf-8"),
    "routewise_filtered_orders.csv",
    "text/csv",
)

with st.expander("Metric definitions"):
    st.markdown(
        """
        - **Completion rate:** completed orders divided by all order requests.
        - **GMV:** order value after discounts for completed orders.
        - **Platform revenue:** platform commission revenue on completed orders.
        - **Fulfillment cost:** estimated variable delivery cost on completed orders.
        - **Contribution:** platform revenue minus fulfillment cost, before fixed overhead.
        - **Revenue after acquisition spend:** platform revenue minus allocated acquisition cost; a simplified proxy, not fully attributed CAC or profit.
        - **Cohort retention:** customers active in a month divided by customers whose first observed order month is the cohort month.
        """
    )

st.caption("All data is synthetic. Rupee values and business assumptions are illustrative.")


