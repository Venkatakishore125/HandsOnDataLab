"""Build an order-level Olist analytical dataset from downloaded CSV files."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

def read_csv(name: str, required: bool = True):
    path = RAW / name
    if not path.exists():
        if required:
            raise FileNotFoundError(f"Missing {path}. Download the Olist dataset and place its CSV files in data/raw/.")
        return None
    return pd.read_csv(path)

def main():
    orders = read_csv("olist_orders_dataset.csv")
    items = read_csv("olist_order_items_dataset.csv")
    customers = read_csv("olist_customers_dataset.csv", required=False)
    products = read_csv("olist_products_dataset.csv", required=False)
    translations = read_csv("product_category_name_translation.csv", required=False)
    reviews = read_csv("olist_order_reviews_dataset.csv", required=False)

    required_orders = {"order_id", "customer_id", "order_status", "order_purchase_timestamp"}
    required_items = {"order_id", "order_item_id", "product_id", "price", "freight_value"}
    if not required_orders.issubset(orders.columns):
        raise ValueError(f"Orders file missing columns: {sorted(required_orders - set(orders.columns))}")
    if not required_items.issubset(items.columns):
        raise ValueError(f"Order items file missing columns: {sorted(required_items - set(items.columns))}")

    orders["order_purchase_timestamp"] = pd.to_datetime(orders["order_purchase_timestamp"], errors="coerce")
    for col in ["order_delivered_customer_date", "order_estimated_delivery_date"]:
        if col in orders:
            orders[col] = pd.to_datetime(orders[col], errors="coerce")

    items["price"] = pd.to_numeric(items["price"], errors="coerce").fillna(0)
    items["freight_value"] = pd.to_numeric(items["freight_value"], errors="coerce").fillna(0)
    item_agg = items.groupby("order_id", as_index=False).agg(
        item_count=("order_item_id", "count"),
        item_value=("price", "sum"),
        freight_value=("freight_value", "sum"),
        product_count=("product_id", "nunique"),
    )
    df = orders.merge(item_agg, on="order_id", how="left")
    df[["item_count", "item_value", "freight_value", "product_count"]] = df[
        ["item_count", "item_value", "freight_value", "product_count"]
    ].fillna(0)
    df["order_value"] = df["item_value"] + df["freight_value"]
    df["purchase_month"] = df["order_purchase_timestamp"].dt.to_period("M").astype("string")

    if customers is not None and {"customer_id", "customer_state"}.issubset(customers.columns):
        df = df.merge(customers[["customer_id", "customer_state"]].drop_duplicates("customer_id"),
                      on="customer_id", how="left")
    if orders.get("order_delivered_customer_date") is not None:
        df["delivery_days"] = (
            df["order_delivered_customer_date"] - df["order_purchase_timestamp"]
        ).dt.total_seconds() / 86400
        if "order_estimated_delivery_date" in df:
            df["is_late_delivery"] = (
                df["order_delivered_customer_date"] > df["order_estimated_delivery_date"]
            ).astype("boolean")

    if products is not None and {"product_id", "product_category_name"}.issubset(products.columns):
        cat = products[["product_id", "product_category_name"]].drop_duplicates("product_id")
        if translations is not None and {"product_category_name", "product_category_name_english"}.issubset(translations.columns):
            cat = cat.merge(translations, on="product_category_name", how="left")
            cat["category"] = cat["product_category_name_english"].fillna(cat["product_category_name"])
        else:
            cat["category"] = cat["product_category_name"]
        item_cat = items.merge(cat[["product_id", "category"]], on="product_id", how="left")
        cat_agg = item_cat.groupby("order_id", as_index=False).agg(
            categories=("category", lambda s: ", ".join(sorted(set(s.dropna().astype(str)))))
        )
        df = df.merge(cat_agg, on="order_id", how="left")

    if reviews is not None and {"order_id", "review_score"}.issubset(reviews.columns):
        rev = reviews.groupby("order_id", as_index=False).agg(review_score=("review_score", "mean"))
        df = df.merge(rev, on="order_id", how="left")

    duplicate_orders = int(df["order_id"].duplicated().sum())
    missing_purchase_dates = int(df["order_purchase_timestamp"].isna().sum())
    print(f"Rows: {len(df):,}")
    print(f"Duplicate order IDs after aggregation: {duplicate_orders}")
    print(f"Missing purchase timestamps: {missing_purchase_dates}")
    print("Missing values by column:")
    print(df.isna().sum().sort_values(ascending=False).head(15).to_string())

    output = OUT / "orders_enriched.csv"
    df.to_csv(output, index=False)
    print(f"Saved: {output}")

if __name__ == "__main__":
    main()
