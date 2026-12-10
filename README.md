# RouteWise | Last-Mile Growth Analytics

An end-to-end growth analytics portfolio project for a fictional last-mile logistics marketplace. RouteWise turns synthetic order data into an interactive Streamlit dashboard, reusable Python analyses, PostgreSQL queries, and an Excel workbook.

> **Data note:** This is an independently built educational case study. The dataset is synthetic and is not Porter data; the project is not affiliated with Porter and does not describe any real company's customers, systems, or performance.

## Dashboard demo

The screenshots below show the dashboard and its main analysis views. Run the app locally using the instructions below to interact with the filters and download filtered orders.

### Executive KPI summary and dashboard filters

![RouteWise dashboard overview](demo/Screenshot%202026-12-10%20184305.png)

### Acquisition channel performance and city unit economics

![Channel performance and city contribution charts](demo/Screenshot%202026-12-10%20184324.png)

### Monthly performance trends

![Monthly GMV and platform revenue trends](demo/Screenshot%202026-12-10%20184339.png)

### Customer cohort retention

![Customer retention by cohort month](demo/Screenshot%202026-12-10%20184356.png)

### Filtered order records

![Filtered order records in the dashboard](demo/Screenshot%202026-12-10%20184411.png)

### Metric definitions and downloadable data

![Dashboard metric definitions and download control](demo/Screenshot%202026-12-10%20184424.png)

## What this project covers

- **Interactive dashboard:** filter by city, acquisition channel, order status, and order date; inspect headline KPIs, charts, cohorts, and filtered orders.
- **Growth and unit economics:** request completion, GMV, platform revenue, fulfillment cost, contribution before fixed overhead, and acquisition spend.
- **Customer retention:** monthly cohorts based on each customer's first observed order month.
- **Reusable analysis:** data validation and channel, city, monthly, and cohort summaries in Pandas and NumPy.
- **SQL:** table schema and example PostgreSQL analysis queries, including aggregations, CTEs, and window functions.
- **Excel:** workbook with KPI tables and charts.
- **Executive readout:** findings, caveats, next analyses, and a proposed experiment in `reports/executive_readout.md`.

## Dataset

`data/orders.csv` contains 12,000 synthetic order requests across five cities and five acquisition channels, covering January 1 through September 27, 2026. The generator uses a fixed random seed, so the sample can be reproduced. Fields include timestamps, customer and segment identifiers, city, channel, vehicle, distance, order status, GMV, platform revenue, fulfillment cost, and an illustrative acquisition cost.

All metrics and business assumptions are illustrative. In particular, acquisition cost is assigned per order by channel, so it should not be presented as customer-level CAC. Contribution is platform revenue minus estimated fulfillment cost and excludes fixed overhead. Cohort retention is based on observed activity and recent cohorts have shorter follow-up windows.

## Repository layout

```text
.
├── app.py                         # Streamlit dashboard
├── data/
│   └── orders.csv                 # Synthetic order-level dataset
├── demo/                          # Dashboard screenshots embedded above
├── excel/
│   └── RouteWise_Growth_Analytics.xlsx
├── reports/                       # KPI outputs, data quality, executive readout
├── sql/
│   ├── schema.sql                 # PostgreSQL table definition
│   └── analysis_queries.sql       # Example analysis queries
├── src/
│   ├── analysis.py                # Reusable analytics pipeline
│   └── generate_data.py           # Synthetic dataset generator
├── tests/
│   └── test_analysis.py
├── requirements.txt
└── README.md
```

## Run the dashboard

Python 3.10 or later is recommended.

```bash
python -m venv .venv
```

Activate the environment, then install dependencies and start the app:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
# source .venv/bin/activate

python -m pip install -r requirements.txt
streamlit run app.py
```

The dashboard reads the included CSV. It requires no database, API key, or external service.

## Rebuild the data and reports

Regenerate the 12,000-row synthetic dataset with the fixed seed:

```bash
python -m src.generate_data
```

Regenerate the channel, city, monthly, cohort, and data-quality outputs under `reports/`:

```bash
python -m src.analysis
```

## Explore the SQL

The SQL examples target PostgreSQL. Create the table using `sql/schema.sql`, then load the CSV in `psql`:

```sql
\copy orders FROM 'data/orders.csv' WITH (FORMAT csv, HEADER true);
```

Run the analysis examples in `sql/analysis_queries.sql`.

## Project integrity

Present this work as a portfolio case study using synthetic data. The observed differences between channels or cities are descriptive and do not establish causation. The proposed experiment in the executive readout is a design suggestion; the included dataset contains no experiment assignments or test results.
