
import pandas as pd
import numpy as np
from pathlib import Path
from itertools import product

# ==========================================
# CONFIGURATION
# ==========================================

RAW = Path("data/raw")
CLEAN = Path("data/cleaned")
OUTPUT = Path("dashboard_data")

OUTPUT.mkdir(exist_ok=True)

print("=" * 60)
print("PUBLIC DASHBOARD DATA PREPARATION")
print("=" * 60)

# ==========================================
# LOAD DATA
# ==========================================

orders = pd.read_csv(
    CLEAN / "orders_with_economics.csv",
    parse_dates=["created_at_ist"]
)

assignment = pd.read_csv(
    RAW / "experiment_assignment.csv"
)

calendar = pd.read_csv(
    CLEAN / "store_night_calendar.csv",
    parse_dates=["order_date"]
)

orders = orders.merge(
    assignment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="left",
    validate="many_to_one"
)

assert orders["experiment_group"].notna().all()

launch = pd.Timestamp("2026-09-28")

orders["week"] = (
    (orders["created_at_ist"].dt.normalize() - launch)
    .dt.days // 7
) + 1

orders["on_time_flag"] = (
    orders["delivered_minutes"]
    <= orders["promised_minutes"]
).astype(int)

calendar["week"] = (
    (calendar["order_date"] - launch).dt.days // 7
) + 1

# ==========================================
# AGGREGATE FINANCIAL DATA
# ==========================================

dimensions = [
    "city",
    "hour_band",
    "week",
    "experiment_group"
]

summary = orders.groupby(
    dimensions, as_index=False
).agg(
    orders=("order_id", "count"),
    gross_gmv=("gmv", "sum"),
    net_gmv=("net_gmv", "sum"),
    refunds=("refund_amount", "sum"),
    net_revenue=("net_revenue", "sum"),
    rider_cost=("rider_cost", "sum"),
    packaging_cost=("packaging_cost", "sum"),
    store_cost=("night_store_cost", "sum"),
    contribution_margin=("contribution_margin", "sum"),
    on_time_orders=("on_time_flag", "sum")
)

# ==========================================
# ZERO-ORDER STORE COST ACCOUNTING
# ==========================================

zero_cost = calendar.groupby(
    ["city", "week"], as_index=False
)["zero_order_cost"].sum()

zero_cost = zero_cost[
    zero_cost["zero_order_cost"] > 0
].copy()

group_share = (
    assignment["experiment_group"]
    .value_counts(normalize=True)
    .rename_axis("experiment_group")
    .reset_index(name="share")
)

zero_cost = zero_cost.merge(
    group_share, how="cross"
)

zero_cost["zero_order_cost"] *= zero_cost["share"]
zero_cost["hour_band"] = "Night"

summary = summary.merge(
    zero_cost[dimensions + ["zero_order_cost"]],
    on=dimensions,
    how="outer"
)

numeric_columns = [
    c for c in summary.columns
    if c not in dimensions
]

summary[numeric_columns] = (
    summary[numeric_columns].fillna(0)
)

summary["store_cost"] += summary["zero_order_cost"]

summary["contribution_margin"] -= (
    summary["zero_order_cost"]
)

summary["aov"] = (
    summary["gross_gmv"]
    / summary["orders"].replace(0, np.nan)
)

summary["margin_per_order"] = (
    summary["contribution_margin"]
    / summary["orders"].replace(0, np.nan)
)

summary["on_time_pct"] = (
    100 * summary["on_time_orders"]
    / summary["orders"].replace(0, np.nan)
)

# ==========================================
# EXACT REPEAT RATE FOR EVERY FILTER
# ==========================================

cities = ["All"] + sorted(
    orders["city"].unique().tolist()
)

bands = ["All", "Day", "Night"]

weeks = ["All"] + sorted(
    orders["week"].unique().tolist()
)

groups = ["All"] + sorted(
    orders["experiment_group"].unique().tolist()
)

customer_counts = orders.groupby(
    ["customer_id"] + dimensions,
    as_index=False
).size()

customer_counts = customer_counts.rename(
    columns={"size": "order_count"}
)

repeat_results = []

for city, band, week, group in product(
    cities, bands, weeks, groups
):

    filtered = customer_counts

    if city != "All":
        filtered = filtered[
            filtered["city"] == city
        ]

    if band != "All":
        filtered = filtered[
            filtered["hour_band"] == band
        ]

    if week != "All":
        filtered = filtered[
            filtered["week"] == week
        ]

    if group != "All":
        filtered = filtered[
            filtered["experiment_group"] == group
        ]

    counts = filtered.groupby(
        "customer_id"
    )["order_count"].sum()

    total_customers = len(counts)
    repeat_customers = int((counts >= 2).sum())

    repeat_rate = (
        100 * repeat_customers / total_customers
        if total_customers else 0
    )

    repeat_results.append({
        "city": city,
        "hour_band": band,
        "week": str(week),
        "experiment_group": group,
        "customers": total_customers,
        "repeat_customers": repeat_customers,
        "repeat_rate_pct": repeat_rate
    })

repeat_table = pd.DataFrame(repeat_results)

# ==========================================
# VALIDATION
# ==========================================

assert summary["orders"].sum() == 173726

night = summary[
    summary["hour_band"] == "Night"
]

assert night["orders"].sum() == 29343

assert np.isclose(
    night["contribution_margin"].sum(),
    -714893.05,
    atol=0.1
)

assert np.isclose(
    summary["store_cost"].sum(),
    2060800,
    atol=0.1
)

night_repeat = repeat_table[
    (repeat_table["city"] == "All")
    & (repeat_table["hour_band"] == "Night")
    & (repeat_table["week"] == "All")
    & (repeat_table["experiment_group"] == "All")
].iloc[0]

assert night_repeat["customers"] == 8968
assert night_repeat["repeat_customers"] == 7687

assert "customer_id" not in summary.columns
assert "customer_id" not in repeat_table.columns

# ==========================================
# EXPORT PUBLIC DATA
# ==========================================

summary.round(6).to_csv(
    OUTPUT / "public_metrics.csv",
    index=False
)

repeat_table.round(6).to_csv(
    OUTPUT / "public_repeat_rates.csv",
    index=False
)

print("\nVALIDATION RESULTS")
print("Financial aggregate rows:", len(summary))
print("Repeat rate combinations:", len(repeat_table))
print("Total orders:", int(summary["orders"].sum()))
print("Night orders:", int(night["orders"].sum()))

print(
    "Night contribution margin:",
    round(night["contribution_margin"].sum(), 2)
)

print(
    "Night repeat rate:",
    round(night_repeat["repeat_rate_pct"], 2)
)

print(
    "Total store cost:",
    round(summary["store_cost"].sum(), 2)
)

print("Customer identifiers exported: No")

print("\nGenerated files:")
print("dashboard_data/public_metrics.csv")
print("dashboard_data/public_repeat_rates.csv")

print("\nAll validation checks passed")

print("=" * 60)
print("PUBLIC DASHBOARD DATA READY")
print("=" * 60)
