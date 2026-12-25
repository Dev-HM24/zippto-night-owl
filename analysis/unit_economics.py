
import pandas as pd
import numpy as np
import json
from pathlib import Path

RAW = Path("data/raw")
CLEAN = Path("data/cleaned")
REPORT = Path("reports")

REPORT.mkdir(parents=True, exist_ok=True)

LAUNCH = pd.Timestamp("2026-09-28")

print("=" * 60)
print("M2 - UNIT ECONOMICS")
print("=" * 60)

# 1. Load datasets

orders = pd.read_csv(
    CLEAN / "cleaned_orders.csv",
    parse_dates=["created_at_ist"]
)

stores = pd.read_csv(
    RAW / "stores.csv"
)

rider_cost = pd.read_csv(
    RAW / "cost_rider_by_hour.csv"
)

transactions = pd.read_csv(
    CLEAN / "cleaned_transactions.csv",
    parse_dates=["created_at_ist"]
)

with open(RAW / "cost_sheet.json") as f:
    costs = json.load(f)

gross_margin = costs["gross_margin_on_goods"]

packaging_cost = costs[
    "packaging_cost_per_order"
]

night_cost = costs[
    "night_store_cost_per_store_per_night_inr"
]

# 2. Select post-launch delivered orders

orders = orders.loc[
    orders["created_at_ist"] >= LAUNCH
].copy()

orders["order_date"] = (
    orders["created_at_ist"].dt.normalize()
)

orders["hour"] = (
    orders["created_at_ist"].dt.hour
)

orders["hour_band"] = np.where(
    orders["hour"].between(0, 3),
    "Night",
    "Day"
)

print("\nPost-launch delivered orders:", len(orders))

# 3. Calculate revenue

orders["net_gmv"] = (
    orders["gmv"] - orders["refund_amount"]
)

orders["net_revenue"] = (
    gross_margin *
    (orders["net_gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

# 4. Calculate rider costs

orders = orders.merge(
    rider_cost,
    on="hour",
    how="left",
    validate="many_to_one"
)

assert orders["rider_cost_per_order"].notna().all()

orders["rider_cost"] = (
    orders["rider_cost_per_order"]
)

# 5. Packaging cost

orders["packaging_cost"] = packaging_cost

# 6. Identify night-enabled stores

night_stores = stores.loc[
    stores["night_enabled"] == True,
    ["store_id", "city"]
].copy()

print("Night-enabled stores:", len(night_stores))

# 7. Generate complete store-night calendar

# End of the 16-week observation period.
# Refunds recorded after this date must not
# extend the store operating cost calendar.

end_date = pd.Timestamp("2026-11-22")

dates = pd.DataFrame({
    "order_date": pd.date_range(
        start=LAUNCH,
        end=end_date,
        freq="D"
    )
})

calendar = night_stores.merge(
    dates,
    how="cross"
)

# 8. Count orders for each store-night

night_orders = orders.loc[
    orders["hour_band"] == "Night"
].copy()

night_counts = (
    night_orders
    .groupby(["store_id", "order_date"])
    .size()
    .reset_index(name="night_orders")
)

calendar = calendar.merge(
    night_counts,
    on=["store_id", "order_date"],
    how="left"
)

calendar["night_orders"] = (
    calendar["night_orders"]
    .fillna(0)
    .astype(int)
)

calendar["night_store_cost"] = night_cost

calendar["zero_order_cost"] = np.where(
    calendar["night_orders"] == 0,
    night_cost,
    0
)

calendar["cost_per_order"] = (
    night_cost /
    calendar["night_orders"].replace(0, np.nan)
).fillna(0)

# 9. Allocate store cost to night orders

orders = orders.merge(
    calendar[
        [
            "store_id",
            "order_date",
            "cost_per_order"
        ]
    ],
    on=["store_id", "order_date"],
    how="left",
    validate="many_to_one"
)

orders["night_store_cost"] = np.where(
    orders["hour_band"] == "Night",
    orders["cost_per_order"].fillna(0),
    0
)

# 10. Calculate contribution margin

orders["contribution_margin"] = (
    orders["net_revenue"]
    - orders["rider_cost"]
    - orders["packaging_cost"]
    - orders["night_store_cost"]
)

# 11. Aggregate by city and hour band

summary = (
    orders.groupby(["city", "hour_band"])
    .agg(
        orders=("order_id", "count"),
        gross_gmv=("gmv", "sum"),
        refunds=("refund_amount", "sum"),
        net_gmv=("net_gmv", "sum"),
        discounts=("discount", "sum"),
        delivery_fees=("delivery_fee", "sum"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        allocated_store_cost=("night_store_cost", "sum"),
        order_contribution=("contribution_margin", "sum")
    )
    .reset_index()
)

# 12. Include zero-order store-night costs

zero_costs = (
    calendar.groupby("city")["zero_order_cost"]
    .sum()
    .reset_index()
)

zero_costs["hour_band"] = "Night"

summary = summary.merge(
    zero_costs,
    on=["city", "hour_band"],
    how="outer"
)

numeric_columns = summary.select_dtypes(
    include="number"
).columns

summary[numeric_columns] = (
    summary[numeric_columns].fillna(0)
)

summary["total_store_cost"] = (
    summary["allocated_store_cost"]
    + summary["zero_order_cost"]
)

summary["total_contribution_margin"] = (
    summary["order_contribution"]
    - summary["zero_order_cost"]
)

summary["margin_per_order"] = (
    summary["total_contribution_margin"]
    / summary["orders"].replace(0, np.nan)
)

summary["aov"] = (
    summary["gross_gmv"]
    / summary["orders"].replace(0, np.nan)
)

# 13. Overall day vs night comparison

comparison = (
    summary.groupby("hour_band")
    .agg(
        orders=("orders", "sum"),
        gross_gmv=("gross_gmv", "sum"),
        net_gmv=("net_gmv", "sum"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        total_store_cost=("total_store_cost", "sum"),
        contribution_margin=(
            "total_contribution_margin", "sum"
        )
    )
    .reset_index()
)

comparison["margin_per_order"] = (
    comparison["contribution_margin"]
    / comparison["orders"].replace(0, np.nan)
)

# 14. Validate cost reconciliation

expected_store_cost = (
    len(calendar) * night_cost
)

actual_store_cost = (
    orders["night_store_cost"].sum()
    + calendar["zero_order_cost"].sum()
)

assert np.isclose(
    expected_store_cost,
    actual_store_cost
), "Night store cost reconciliation failed"

assert len(orders) == orders["order_id"].nunique()

print("\nSTORE COST VALIDATION")

print("Analysis end date:", end_date.date())
print("Total nights:", len(dates))
print("Total store-nights:", len(calendar))

print(
    "Zero-order store-nights:",
    (calendar["night_orders"] == 0).sum()
)

print(
    "Expected store cost:",
    round(expected_store_cost, 2)
)

print(
    "Actual store cost:",
    round(actual_store_cost, 2)
)

print(
    "Zero-order store cost:",
    round(calendar["zero_order_cost"].sum(), 2)
)

print("\nCITY AND HOUR BAND ECONOMICS:")

print(
    summary[
        [
            "city",
            "hour_band",
            "orders",
            "net_revenue",
            "total_store_cost",
            "total_contribution_margin",
            "margin_per_order"
        ]
    ].round(2).to_string(index=False)
)

print("\nDAY VS NIGHT COMPARISON:")

print(
    comparison.round(2).to_string(index=False)
)

print("\nNIGHT CITY PROFITABILITY RANKING:")

print(
    summary.loc[
        summary["hour_band"] == "Night",
        [
            "city",
            "orders",
            "total_contribution_margin",
            "margin_per_order"
        ]
    ]
    .sort_values("margin_per_order")
    .round(2)
    .to_string(index=False)
)

# 15. Export results

orders.to_csv(
    CLEAN / "orders_with_economics.csv",
    index=False
)

calendar.to_csv(
    CLEAN / "store_night_calendar.csv",
    index=False
)

summary.round(4).to_csv(
    REPORT / "unit_economics_by_city.csv",
    index=False
)

comparison.round(4).to_csv(
    REPORT / "day_vs_night_economics.csv",
    index=False
)

print("\n" + "=" * 60)
print("M2 - UNIT ECONOMICS COMPLETED")
print("=" * 60)
