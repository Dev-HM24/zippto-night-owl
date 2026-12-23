
import pandas as pd
from pathlib import Path

# File paths
RAW_DIR = Path("data/raw")
CLEAN_DIR = Path("data/cleaned")
REPORT_DIR = Path("reports")

CLEAN_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
orders = pd.read_csv(
    RAW_DIR / "orders.csv",
    low_memory=False
)

audit = []

def record(metric, value):
    audit.append({
        "metric": metric,
        "value": value
    })
    print(f"{metric}: {value}")

print("=" * 60)
print("M1 - DATA QUALITY AND CLEANING")
print("=" * 60)

# 1. Original dataset
record("Raw order rows", len(orders))

# 2. Remove exact duplicates
exact_duplicates = orders.duplicated().sum()

record("Exact duplicates", exact_duplicates)

orders = orders.drop_duplicates().copy()

record("Rows after exact deduplication", len(orders))

# 3. Standardise city names
print("\nOriginal city values:")
print(orders["city"].value_counts())

city_map = {
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "hyderabad": "Hyderabad"
}

original_city = orders["city"].copy()

city_key = (
    orders["city"]
    .str.strip()
    .str.lower()
)

mapped_city = city_key.map(city_map)

orders["city"] = mapped_city.fillna(
    original_city.str.strip()
)

record(
    "City names corrected",
    (original_city != orders["city"]).sum()
)

print("\nStandardised city values:")
print(orders["city"].value_counts())

# 4. Convert timestamps to IST
timestamps = orders["created_at"].str.strip()

utc_mask = timestamps.str.endswith("Z")

record("UTC rows after exact deduplication", utc_mask.sum())

raw_utc_count = (
    pd.read_csv(
        RAW_DIR / "orders.csv",
        usecols=["created_at"]
    )["created_at"]
    .str.strip()
    .str.endswith("Z")
    .sum()
)

record("UTC rows in original raw dataset", raw_utc_count)

orders["created_at_ist"] = pd.NaT

utc_times = pd.to_datetime(
    timestamps.loc[utc_mask],
    format="mixed",
    utc=True,
    errors="coerce"
)

orders.loc[utc_mask, "created_at_ist"] = (
    utc_times
    .dt.tz_convert("Asia/Kolkata")
    .dt.tz_localize(None)
)

orders.loc[~utc_mask, "created_at_ist"] = (
    pd.to_datetime(
        timestamps.loc[~utc_mask],
        format="mixed",
        errors="coerce"
    )
)

record(
    "Invalid timestamps",
    orders["created_at_ist"].isna().sum()
)

# 5. Remove test orders
test_mask = (
    orders["is_test"]
    .astype(str)
    .str.lower()
    .eq("true")
)

record("Test rows excluded", test_mask.sum())

orders = orders.loc[~test_mask].copy()

# 6. Inspect repeated order IDs
duplicate_id_mask = orders.duplicated(
    subset=["order_id"],
    keep=False
)

record(
    "Rows with repeated order IDs",
    duplicate_id_mask.sum()
)

duplicate_orders = orders.loc[
    duplicate_id_mask
].sort_values("order_id")

duplicate_orders.to_csv(
    CLEAN_DIR / "duplicate_id_review.csv",
    index=False
)

# 7. Inspect negative GMV and refunds
negative_mask = orders["gmv"] < 0

record("Negative GMV rows", negative_mask.sum())

refunds = orders.loc[negative_mask].copy()

refunds.to_csv(
    CLEAN_DIR / "refund_review.csv",
    index=False
)

# 8. Inspect order statuses
print("\nORDER STATUS COUNTS:")
print(orders["status"].value_counts())

print("\nMISSING DELIVERY TIMES BY STATUS:")
print(
    orders.groupby("status")[
        "delivered_minutes"
    ].apply(lambda x: x.isna().sum())
)

print("\nSAMPLE REPEATED ORDER IDS:")
print(
    duplicate_orders.head(10).to_string(
        index=False
    )
)

print("\nSAMPLE REFUND RECORDS:")
print(
    refunds.head(5).to_string(
        index=False
    )
)

# 9. Save intermediate data
orders.to_csv(
    CLEAN_DIR / "orders_stage1.csv",
    index=False
)

# 10. Save audit report
pd.DataFrame(audit).to_csv(
    REPORT_DIR / "data_quality_audit_stage1.csv",
    index=False
)

print("\n" + "=" * 60)
print("M1 STAGE 1 COMPLETED")
print("=" * 60)
