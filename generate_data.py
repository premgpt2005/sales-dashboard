"""
Generates a realistic synthetic sales dataset for the Sales Analytics Dashboard.
Mimics a typical retail/e-commerce sales export: 2 years of daily transactions
across regions, product categories, and sales reps.
"""
import numpy as np
import pandas as pd

np.random.seed(42)

# ---- Dimensions ----
regions = ["North", "South", "East", "West", "Central"]
categories = {
    "Electronics": ["Laptop", "Smartphone", "Headphones", "Smartwatch", "Tablet"],
    "Furniture": ["Office Chair", "Desk", "Bookshelf", "Sofa", "Cabinet"],
    "Clothing": ["T-Shirt", "Jeans", "Jacket", "Sneakers", "Cap"],
    "Groceries": ["Rice", "Cooking Oil", "Snacks", "Beverages", "Spices"],
    "Home Appliances": ["Microwave", "Mixer", "Air Fryer", "Vacuum Cleaner", "Iron"],
}
sales_reps = [
    "Aditi Sharma", "Rohan Mehta", "Priya Nair", "Karan Verma", "Sneha Iyer",
    "Arjun Kapoor", "Meera Das", "Vikram Singh", "Ananya Roy", "Suresh Kumar",
]

# Base price ranges per category (INR)
price_ranges = {
    "Electronics": (2000, 60000),
    "Furniture": (1500, 25000),
    "Clothing": (400, 4000),
    "Groceries": (50, 800),
    "Home Appliances": (1200, 15000),
}

# ---- Date range: 2 years of daily data ----
date_range = pd.date_range(start="2024-01-01", end="2025-12-31", freq="D")

rows = []
order_id = 100000

for date in date_range:
    # seasonal boost: Oct-Dec (festive season) and weekends get more orders
    month_boost = 1.6 if date.month in (10, 11, 12) else 1.0
    weekend_boost = 1.3 if date.weekday() >= 5 else 1.0
    n_orders = int(np.random.poisson(lam=18 * month_boost * weekend_boost))

    for _ in range(n_orders):
        order_id += 1
        category = np.random.choice(list(categories.keys()))
        product = np.random.choice(categories[category])
        region = np.random.choice(regions, p=[0.25, 0.2, 0.2, 0.2, 0.15])
        rep = np.random.choice(sales_reps)

        low, high = price_ranges[category]
        unit_price = round(np.random.uniform(low, high), 2)
        quantity = np.random.randint(1, 6)

        # discount more likely in festive months
        discount_pct = np.random.choice(
            [0, 5, 10, 15, 20],
            p=[0.5, 0.2, 0.15, 0.1, 0.05] if date.month not in (10, 11, 12)
            else [0.25, 0.2, 0.25, 0.2, 0.1],
        )

        gross_sales = round(unit_price * quantity, 2)
        discount_amt = round(gross_sales * discount_pct / 100, 2)
        net_sales = round(gross_sales - discount_amt, 2)

        cost_ratio = np.random.uniform(0.55, 0.75)
        cost = round(net_sales * cost_ratio, 2)
        profit = round(net_sales - cost, 2)

        rows.append({
            "order_id": order_id,
            "order_date": date.strftime("%Y-%m-%d"),
            "region": region,
            "category": category,
            "product": product,
            "sales_rep": rep,
            "quantity": quantity,
            "unit_price": unit_price,
            "discount_pct": discount_pct,
            "gross_sales": gross_sales,
            "net_sales": net_sales,
            "cost": cost,
            "profit": profit,
        })

df = pd.DataFrame(rows)
df.to_csv("sales_data.csv", index=False)
print(f"Generated {len(df):,} rows -> sales_data.csv")
print(df.head())
