# E-Commerce Business Intelligence & Sales Analytics

An industry-style Data Analyst portfolio project using the Brazilian E-Commerce Public Dataset by Olist. It demonstrates data profiling, Python ETL, PostgreSQL modeling, business SQL, KPI analysis, and an interactive Streamlit dashboard.

## Business problem

An e-commerce leadership team needs to understand sales performance, order trends, product/category contribution, customer behavior, and delivery reliability to make better operational decisions.

## Dataset

Download the **Brazilian E-Commerce Public Dataset by Olist** from Kaggle:
https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

The dataset contains orders, order items, customers, products, sellers, payments, reviews, geolocation, and category translations.

**Dataset note:** The Kaggle dataset is not redistributed in this repository. Download it yourself and place the CSV files in `data/raw/`. It is historical data (2016–2018), so do not interpret it as current market performance. Review the dataset's CC BY-NC-SA 4.0 terms before reuse or redistribution.

## Project structure

```text
ecommerce-business-intelligence/
├── app.py
├── requirements.txt
├── src/
│   └── build_dataset.py
├── sql/
│   ├── schema.sql
│   └── analysis_queries.sql
├── data/
│   ├── raw/          # Downloaded Olist CSVs (not committed)
│   └── processed/    # Generated outputs (not committed)
└── .gitignore
```

## Quick start

1. Download and extract the Olist CSV files into `data/raw/`.
2. Create a Python environment and install dependencies:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

3. Build the analytical dataset:

```bash
python src/build_dataset.py
```

4. Run the dashboard:

```bash
streamlit run app.py
```

The dashboard also supports uploading the orders and order-items CSVs directly, so it can be tested without configuring a database.

## Dashboard KPIs

- Gross merchandise value proxy: item price plus freight value for delivered orders
- Delivered orders and average order value
- Monthly revenue trend
- Order status distribution
- Top product categories (when the product and category translation files are supplied)
- Delivery performance and review score (when available)

**Metric definitions:** Revenue is calculated as item price plus freight for delivered orders. This is an analytical proxy, not accounting revenue or net profit. Average order value is delivered-order revenue divided by delivered orders. The dataset does not provide product cost, so profit is not calculated.

## PostgreSQL

Run `sql/schema.sql` to create a starter relational model, then use `sql/analysis_queries.sql` for business questions. Load the source CSVs into matching staging tables before running the queries. Adjust schema/table names if your database uses a different naming convention.

## Data quality checks

The ETL script validates required columns, parses dates, checks duplicate order IDs, and reports missing values. Review its console report before using the outputs for decisions.

## Deployment

Deploy `app.py` on Streamlit Community Cloud with the repository root set to this project directory if deploying from a standalone repository. In this monorepo, set the app file path to:

`projects/ecommerce-business-intelligence/app.py`

Dependencies are in the project's `requirements.txt`. The dashboard accepts CSV uploads and can run without a PostgreSQL connection.

## Limitations

- Olist is a historical Brazilian marketplace dataset, not a live feed.
- Customer repeat-purchase and cohort metrics require careful customer/order grain handling.
- No profit or margin claims are made because product costs are not included.
- Delivery comparisons exclude orders without the required timestamps.

## Attribution

Dataset: Olist, *Brazilian E-Commerce Public Dataset by Olist*, distributed via Kaggle. See the dataset page for license and attribution details:
https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
