
import pandas as pd
from pathlib import Path

RAW = Path("data/raw")
CLEAN = Path("data/cleaned")
REPORT = Path("reports")

CLEAN.mkdir(parents=True, exist_ok=True)
REPORT.mkdir(parents=True, exist_ok=True)

LAUNCH = pd.Timestamp("2026-09-28 00:00:00")

orders = pd.read_csv(
    RAW / "orders.csv",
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
print("M1 - FINAL DATA CLEANING")
print("=" * 60)

# 1. Raw dataset audit
record("Raw rows", len(orders))

raw_count = len(orders)

record(
    "Raw UTC rows",
    orders["created_at"].str.endswith("Z").sum()
)

record(
    "Raw test rows",
    orders["is_test"].sum()
)

# 2. Remove exact duplicates
exact_duplicates = orders.duplicated().sum()

record("Exact duplicates removed", exact_duplicates)

orders = orders.drop_duplicates().copy()

# 3. Standardise all city names
city_map = {
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

original_city = orders["city"].copy()

orders["city"] = (
    orders["city"]
    .str.strip()
    .str.lower()
    .map(city_map)
)

assert orders["city"].notna().all(), \
    "Unrecognised city detected"

record(
    "City names corrected",
    (original_city != orders["city"]).sum()
)

# 4. Convert timestamps into IST
timestamps = orders["created_at"].str.strip()

utc_mask = timestamps.str.endswith("Z")

orders["created_at_ist"] = pd.NaT

orders.loc[utc_mask, "created_at_ist"] = (
    pd.to_datetime(
        timestamps.loc[utc_mask],
        format="mixed",
        utc=True
    )
    .dt.tz_convert("Asia/Kolkata")
    .dt.tz_localize(None)
)

orders.loc[~utc_mask, "created_at_ist"] = (
    pd.to_datetime(
        timestamps.loc[~utc_mask],
        format="mixed"
    )
)

assert orders["created_at_ist"].notna().all(), \
    "Invalid timestamps detected"

record("Invalid timestamps", 0)

# 5. Remove cross-system duplicates
# Prefer app records when both sources agree.

orders["source_priority"] = (
    orders["source_system"]
    .map({"app": 0, "legacy_pos": 1})
    .fillna(2)
)

orders = orders.sort_values(
    "source_priority",
    kind="stable"
)

comparison_columns = [
    col for col in orders.columns
    if col not in [
        "created_at",
        "source_system",
        "source_priority"
    ]
]

before = len(orders)

orders = orders.drop_duplicates(
    subset=comparison_columns,
    keep="first"
).copy()

cross_duplicates = before - len(orders)

record(
    "Cross-system duplicates removed",
    cross_duplicates
)

record(
    "Total duplicates removed",
    exact_duplicates + cross_duplicates
)

remaining_duplicates = orders.duplicated(
    subset=["order_id"],
    keep=False
)

record(
    "Remaining conflicting order IDs",
    remaining_duplicates.sum()
)

if remaining_duplicates.any():
    orders.loc[remaining_duplicates].to_csv(
        CLEAN / "conflicting_orders.csv",
        index=False
    )

    raise ValueError(
        "Conflicting order IDs require review"
    )

orders = orders.drop(columns=["source_priority"])

# 6. Remove test orders
test_mask = (
    orders["is_test"]
    .astype(str)
    .str.lower()
    .eq("true")
)

record("Unique test orders removed", test_mask.sum())

orders = orders.loc[~test_mask].copy()

# 7. Separate order statuses
delivered = orders.loc[
    orders["status"].eq("DELIVERED")
].copy()

refunds = orders.loc[
    orders["status"].eq("REFUNDED")
].copy()

cancelled = orders.loc[
    orders["status"].eq("CANCELLED")
].copy()

assert len(orders) == (
    len(delivered) + len(refunds) + len(cancelled)
), "Unexpected order status"

record("Clean delivered orders", len(delivered))
record("Clean refund rows", len(refunds))
record("Clean cancelled orders", len(cancelled))

# 8. Link refunds to original orders
refunds["original_order_id"] = (
    refunds["order_id"]
    .str.replace(r"-R$", "", regex=True)
)

refunds["refund_amount"] = -refunds["gmv"]

assert refunds["gmv"].lt(0).all(), \
    "Unexpected non-negative refund"

refunds["matched_original"] = (
    refunds["original_order_id"]
    .isin(delivered["order_id"])
)

record(
    "Matched refunds",
    refunds["matched_original"].sum()
)

record(
    "Unmatched refunds",
    (~refunds["matched_original"]).sum()
)

refund_totals = (
    refunds.loc[refunds["matched_original"]]
    .groupby("original_order_id")["refund_amount"]
    .sum()
)

delivered["refund_amount"] = (
    delivered["order_id"]
    .map(refund_totals)
    .fillna(0)
)

delivered["net_gmv"] = (
    delivered["gmv"] -
    delivered["refund_amount"]
)

record(
    "Negative net GMV orders",
    delivered["net_gmv"].lt(0).sum()
)

# 9. Create analysis columns
for df in [orders, delivered, refunds, cancelled]:

    df["hour"] = df["created_at_ist"].dt.hour

    df["hour_band"] = "Day"

    df.loc[
        df["hour"].between(0, 3),
        "hour_band"
    ] = "Night"

    df["post_launch"] = (
        df["created_at_ist"] >= LAUNCH
    )

    df["order_date"] = (
        df["created_at_ist"].dt.date
    )

    df["week_since_launch"] = (
        (
            df["created_at_ist"].dt.normalize()
            - LAUNCH
        ).dt.days // 7
    ) + 1

# 10. Delivery performance
delivered["on_time"] = (
    delivered["delivered_minutes"]
    <= delivered["promised_minutes"]
)

# 11. Final validation
assert delivered["order_id"].is_unique
assert delivered["gmv"].ge(0).all()
assert delivered["delivered_minutes"].notna().all()

assert len(orders) == (
    raw_count
    - exact_duplicates
    - cross_duplicates
    - int(test_mask.sum())
), "Row reconciliation failed"

record("Final clean transaction rows", len(orders))

record(
    "Unique cities",
    orders["city"].nunique()
)

print("\nFINAL CITY COUNTS:")
print(delivered["city"].value_counts())

print("\nFINAL STATUS COUNTS:")
print(orders["status"].value_counts())

# 12. Export cleaned datasets
orders.to_csv(
    CLEAN / "cleaned_transactions.csv",
    index=False
)

delivered.to_csv(
    CLEAN / "cleaned_orders.csv",
    index=False
)

refunds.to_csv(
    CLEAN / "cleaned_refunds.csv",
    index=False
)

cancelled.to_csv(
    CLEAN / "cleaned_cancelled.csv",
    index=False
)

pd.DataFrame(audit).to_csv(
    REPORT / "data_quality_audit.csv",
    index=False
)

print("\n" + "=" * 60)
print("M1 FINAL CLEANING EXECUTED SUCCESSFULLY")
print("=" * 60)
