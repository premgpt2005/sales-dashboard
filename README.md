# Sales Analytics Dashboard

Interactive sales dashboard built with Streamlit, deployed on GCP Cloud Run for live access.

## Project structure
```
sales-dashboard/
├── generate_data.py    # synthetic sales dataset generator (2 yrs, ~16.7k orders)
├── sales_data.csv       # generated dataset
├── eda.py                # exploratory data analysis + chart export
├── chart_*.png           # EDA output charts
├── app.py                 # Streamlit dashboard
├── requirements.txt
├── Dockerfile
└── README.md
```

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
Opens at http://localhost:8501

## Deploy to GCP Cloud Run (from GitHub — recommended)

1. Push this project to a GitHub repo:
   ```bash
   git init
   git add .
   git commit -m "Sales analytics dashboard"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/sales-dashboard.git
   git push -u origin main
   ```

2. **(Optional) Upload data to Cloud Storage** instead of bundling it in the
   container image — keeps the image small and lets you update data without
   rebuilding:
   ```bash
   gsutil mb -l asia-south1 gs://YOUR_BUCKET_NAME
   gsutil cp sales_data.csv gs://YOUR_BUCKET_NAME/
   ```

3. **Connect Cloud Run to the repo** (Console — easiest):
   - Go to **Cloud Run** → **Create Service**
   - Choose **"Continuously deploy from a repository"**
   - Click **Set up with Cloud Build** → authenticate GitHub → select your repo and `main` branch
   - Build type: **Dockerfile** (auto-detected)
   - Set region (e.g. `asia-south1`), allow unauthenticated access
   - If using GCS for data, add env var `GCS_BUCKET=YOUR_BUCKET_NAME` under **Variables**
   - Deploy

   Every push to `main` now auto-rebuilds and redeploys.

4. **Or via CLI** (one-off build + deploy, no auto-trigger):
   ```bash
   gcloud run deploy sales-dashboard \
     --source . \
     --region asia-south1 \
     --allow-unauthenticated \
     --set-env-vars GCS_BUCKET=YOUR_BUCKET_NAME
   ```
   Omit `--set-env-vars` if bundling `sales_data.csv` directly in the image —
   `app.py` falls back to the local CSV automatically when `GCS_BUCKET` isn't set.

5. Cloud Run prints a live HTTPS URL once deployed — that's your public dashboard link.

## Dataset

Synthetic but realistic 2-year retail sales dataset (Jan 2024 – Dec 2025),
~16.7k orders, covering 5 regions, 5 categories (25 products), 10 sales reps,
with seasonal boosts around the festive months (Oct–Dec) and weekends.
Columns: `order_id, order_date, region, category, product, sales_rep,
quantity, unit_price, discount_pct, gross_sales, net_sales, cost, profit`.

## Key features
- KPI cards: total net sales, profit, orders, avg order value
- Monthly sales/profit trend line
- Sales by region and category (bar charts)
- Top 10 performing sales reps
- Filters: date range, region, category — all update KPIs and charts live
- Raw filtered data table (expandable)
