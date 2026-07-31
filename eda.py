"""
Exploratory Data Analysis on the sales dataset.
Produces summary stats + saved chart images (used to sanity-check the data
before wiring it into the Streamlit dashboard).
"""
import pandas as pd
import matplotlib.pyplot as plt

plt.style.use("seaborn-v0_8-darkgrid")

df = pd.read_csv("sales_data.csv", parse_dates=["order_date"])

print("=" * 60)
print("SHAPE:", df.shape)
print("=" * 60)
print("\nNULLS:\n", df.isnull().sum())
print("\nDTYPES:\n", df.dtypes)
print("\nDATE RANGE:", df.order_date.min(), "to", df.order_date.max())

print("\n--- KPIs ---")
total_sales = df["net_sales"].sum()
total_profit = df["profit"].sum()
total_orders = df["order_id"].nunique()
avg_order_value = df["net_sales"].mean()
print(f"Total Net Sales: Rs {total_sales:,.0f}")
print(f"Total Profit: Rs {total_profit:,.0f}")
print(f"Total Orders: {total_orders:,}")
print(f"Avg Order Value: Rs {avg_order_value:,.0f}")

# --- Monthly trend ---
monthly = df.set_index("order_date").resample("ME")["net_sales"].sum()
fig, ax = plt.subplots(figsize=(10, 4))
monthly.plot(ax=ax, marker="o", color="#2563eb")
ax.set_title("Monthly Net Sales Trend")
ax.set_ylabel("Net Sales (Rs )")
plt.tight_layout()
plt.savefig("chart_monthly_trend.png", dpi=120)
plt.close()

# --- Sales by region ---
region_sales = df.groupby("region")["net_sales"].sum().sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(8, 4))
region_sales.plot(kind="bar", ax=ax, color="#16a34a")
ax.set_title("Net Sales by Region")
ax.set_ylabel("Net Sales (Rs )")
plt.tight_layout()
plt.savefig("chart_region_sales.png", dpi=120)
plt.close()

# --- Sales by category ---
cat_sales = df.groupby("category")["net_sales"].sum().sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(8, 4))
cat_sales.plot(kind="barh", ax=ax, color="#f59e0b")
ax.set_title("Net Sales by Category")
ax.set_xlabel("Net Sales (Rs )")
plt.tight_layout()
plt.savefig("chart_category_sales.png", dpi=120)
plt.close()

# --- Profit margin by category ---
margin = df.groupby("category").apply(
    lambda x: (x["profit"].sum() / x["net_sales"].sum()) * 100
).sort_values(ascending=False)
print("\n--- Profit Margin % by Category ---")
print(margin.round(2))

# --- Top regions / reps ---
print("\n--- Top 5 Sales Reps by Net Sales ---")
print(df.groupby("sales_rep")["net_sales"].sum().sort_values(ascending=False).head())

print("\nSaved charts: chart_monthly_trend.png, chart_region_sales.png, chart_category_sales.png")
