"""
Sales Analytics Dashboard
Streamlit app that reads sales_data.csv (locally, or from a GCS bucket when
deployed on Cloud Run — see load_data()) and shows KPIs, trends, and
regional/category performance with interactive filters.
"""
import os
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Sales Analytics Dashboard", layout="wide", page_icon="📊")


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------
@st.cache_data(ttl=600)
def load_data():
    """
    Loads sales data. Locally this reads sales_data.csv from disk.
    On Cloud Run, set the GCS_BUCKET env var to instead pull the file from a
    Cloud Storage bucket (gs://<bucket>/sales_data.csv) so the app doesn't
    depend on local disk state.
    """
    bucket = os.environ.get("GCS_BUCKET")
    if bucket:
        import gcsfs  # only needed in the cloud path
        fs = gcsfs.GCSFileSystem()
        with fs.open(f"{bucket}/sales_data.csv") as f:
            df = pd.read_csv(f, parse_dates=["order_date"])
    else:
        df = pd.read_csv("sales_data.csv", parse_dates=["order_date"])
    return df


df = load_data()

# ---------------------------------------------------------------------------
# Sidebar filters
# ---------------------------------------------------------------------------
st.sidebar.header("Filters")

min_date, max_date = df["order_date"].min(), df["order_date"].max()
date_range = st.sidebar.date_input(
    "Order date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

regions = st.sidebar.multiselect(
    "Region", options=sorted(df["region"].unique()), default=sorted(df["region"].unique())
)
categories = st.sidebar.multiselect(
    "Category", options=sorted(df["category"].unique()), default=sorted(df["category"].unique())
)

mask = (
    (df["order_date"] >= pd.to_datetime(start_date))
    & (df["order_date"] <= pd.to_datetime(end_date))
    & (df["region"].isin(regions))
    & (df["category"].isin(categories))
)
fdf = df.loc[mask]

st.sidebar.markdown(f"**{len(fdf):,}** orders match filters")

# ---------------------------------------------------------------------------
# Header + KPIs
# ---------------------------------------------------------------------------
st.title("📊 Sales Analytics Dashboard")
st.caption("Live sales performance across regions, categories, and time — deployed on GCP Cloud Run")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Net Sales", f"₹{fdf['net_sales'].sum():,.0f}")
col2.metric("Total Profit", f"₹{fdf['profit'].sum():,.0f}")
col3.metric("Total Orders", f"{fdf['order_id'].nunique():,}")
col4.metric("Avg Order Value", f"₹{fdf['net_sales'].mean():,.0f}" if len(fdf) else "₹0")

st.divider()

# ---------------------------------------------------------------------------
# Monthly trend
# ---------------------------------------------------------------------------
st.subheader("Monthly Sales Trend")
monthly = (
    fdf.set_index("order_date")
    .resample("ME")[["net_sales", "profit"]]
    .sum()
    .reset_index()
)
fig_trend = px.line(
    monthly, x="order_date", y=["net_sales", "profit"],
    labels={"order_date": "Month", "value": "₹", "variable": "Metric"},
    markers=True,
)
st.plotly_chart(fig_trend, use_container_width=True)

# ---------------------------------------------------------------------------
# Region + Category breakdown
# ---------------------------------------------------------------------------
c1, c2 = st.columns(2)

with c1:
    st.subheader("Sales by Region")
    region_sales = fdf.groupby("region", as_index=False)["net_sales"].sum().sort_values("net_sales", ascending=False)
    fig_region = px.bar(region_sales, x="region", y="net_sales", color="region",
                         labels={"net_sales": "Net Sales (₹)", "region": "Region"})
    st.plotly_chart(fig_region, use_container_width=True)

with c2:
    st.subheader("Sales by Category")
    cat_sales = fdf.groupby("category", as_index=False)["net_sales"].sum().sort_values("net_sales", ascending=False)
    fig_cat = px.bar(cat_sales, x="net_sales", y="category", orientation="h", color="category",
                      labels={"net_sales": "Net Sales (₹)", "category": "Category"})
    st.plotly_chart(fig_cat, use_container_width=True)

# ---------------------------------------------------------------------------
# Top performers
# ---------------------------------------------------------------------------
st.subheader("Top-Performing Sales Reps")
top_reps = (
    fdf.groupby("sales_rep", as_index=False)["net_sales"]
    .sum()
    .sort_values("net_sales", ascending=False)
    .head(10)
)
fig_reps = px.bar(top_reps, x="sales_rep", y="net_sales",
                   labels={"net_sales": "Net Sales (₹)", "sales_rep": "Sales Rep"})
st.plotly_chart(fig_reps, use_container_width=True)

# ---------------------------------------------------------------------------
# Raw data
# ---------------------------------------------------------------------------
with st.expander("View filtered raw data"):
    st.dataframe(fdf.sort_values("order_date", ascending=False), use_container_width=True)
