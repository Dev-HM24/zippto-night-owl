
import pandas as pd
import numpy as np

from scipy import stats
from statsmodels.stats.proportion import proportions_ztest
from pathlib import Path

RAW = Path("data/raw")
CLEAN = Path("data/cleaned")
REPORT = Path("reports")

REPORT.mkdir(exist_ok=True)

LAUNCH = pd.Timestamp("2026-09-28")
ALPHA = 0.05
CONTROL = "control"
TREATMENT = "free_delivery"

rng = np.random.default_rng(42)

print("=" * 65)
print("M4 - EXPERIMENT ANALYSIS")
print("=" * 65)

# 1. Load datasets

assignment = pd.read_csv(
    RAW / "experiment_assignment.csv"
)

customers = pd.read_csv(
    RAW / "customers.csv"
)

all_orders = pd.read_csv(
    CLEAN / "cleaned_orders.csv",
    parse_dates=["created_at_ist"]
)

economics = pd.read_csv(
    CLEAN / "orders_with_economics.csv",
    parse_dates=["created_at_ist"]
)

calendar = pd.read_csv(
    CLEAN / "store_night_calendar.csv",
    parse_dates=["order_date"]
)

assert assignment["customer_id"].is_unique
assert customers["customer_id"].is_unique

assert set(assignment["experiment_group"]) == {
    CONTROL, TREATMENT
}

# 2. Randomisation validation

group_counts = (
    assignment["experiment_group"]
    .value_counts()
    .reindex([CONTROL, TREATMENT])
)

expected = [
    len(assignment) / 2,
    len(assignment) / 2
]

srm_stat, srm_p = stats.chisquare(
    group_counts.values,
    f_exp=expected
)

print("\nRANDOMISATION CHECK")
print(group_counts.to_string())
print("Total assigned users:", len(assignment))
print("SRM chi-square:", round(srm_stat, 6))
print("SRM p-value:", round(srm_p, 6))

print(
    "Sample ratio mismatch:",
    "Detected" if srm_p < ALPHA
    else "Not detected"
)

# 3. City balance check

users = assignment.merge(
    customers[["customer_id", "city"]],
    on="customer_id",
    how="left",
    validate="one_to_one"
)

assert users["city"].notna().all()

city_balance = pd.crosstab(
    users["city"],
    users["experiment_group"]
)

city_stat, city_p, _, _ = (
    stats.chi2_contingency(city_balance)
)

city_balance_pct = (
    city_balance.div(
        city_balance.sum(axis=0),
        axis=1
    ) * 100
)

print("\nCITY BALANCE - COUNTS")
print(city_balance.to_string())

print("\nCITY BALANCE - PERCENTAGES")
print(city_balance_pct.round(2).to_string())

print("City balance p-value:", round(city_p, 6))

# 4. Pre-launch behaviour balance

pre = all_orders.loc[
    all_orders["created_at_ist"] < LAUNCH
].copy()

pre_metrics = (
    pre.groupby("customer_id")
    .agg(
        pre_orders=("order_id", "count"),
        pre_gmv=("gmv", "sum")
    )
    .reset_index()
)

users = users.merge(
    pre_metrics,
    on="customer_id",
    how="left"
)

users[["pre_orders", "pre_gmv"]] = (
    users[["pre_orders", "pre_gmv"]]
    .fillna(0)
)

balance_results = []

for metric in ["pre_orders", "pre_gmv"]:

    control = users.loc[
        users["experiment_group"] == CONTROL,
        metric
    ]

    treatment = users.loc[
        users["experiment_group"] == TREATMENT,
        metric
    ]

    test = stats.ttest_ind(
        treatment,
        control,
        equal_var=False
    )

    pooled_sd = np.sqrt(
        (treatment.var() + control.var()) / 2
    )

    smd = (
        (treatment.mean() - control.mean())
        / pooled_sd
        if pooled_sd > 0 else 0
    )

    balance_results.append({
        "metric": metric,
        "control_mean": control.mean(),
        "treatment_mean": treatment.mean(),
        "standardised_mean_difference": smd,
        "p_value": test.pvalue
    })

balance = pd.DataFrame(balance_results)

print("\nPRE-LAUNCH BALANCE")
print(balance.round(6).to_string(index=False))

# 5. Select post-launch night orders

night = economics.loc[
    (economics["hour_band"] == "Night") &
    (economics["created_at_ist"] >= LAUNCH)
].copy()

night = night.merge(
    assignment[
        ["customer_id", "experiment_group"]
    ],
    on="customer_id",
    how="left",
    validate="many_to_one"
)

assert night["experiment_group"].notna().all()

# 6. Allocate zero-order store-night costs
# Shared overhead is allocated in proportion
# to assigned users in each group.

zero_cost = calendar["zero_order_cost"].sum()

users["zero_order_cost_share"] = (
    zero_cost / len(users)
)

# 7. Create customer-level experiment dataset

night_metrics = (
    night.groupby("customer_id")
    .agg(
        night_orders=("order_id", "count"),
        gross_gmv=("gmv", "sum"),
        net_gmv=("net_gmv", "sum"),
        net_revenue=("net_revenue", "sum"),
        delivery_fees=("delivery_fee", "sum"),
        order_margin=("contribution_margin", "sum")
    )
    .reset_index()
)

users = users.merge(
    night_metrics,
    on="customer_id",
    how="left"
)

metric_columns = [
    "night_orders",
    "gross_gmv",
    "net_gmv",
    "net_revenue",
    "delivery_fees",
    "order_margin"
]

users[metric_columns] = (
    users[metric_columns].fillna(0)
)

users["converted"] = (
    users["night_orders"] > 0
).astype(int)

users["repeat_customer"] = (
    users["night_orders"] >= 2
).astype(int)

users["contribution_margin"] = (
    users["order_margin"]
    - users["zero_order_cost_share"]
)

# 8. Calculate group metrics

summary = (
    users.groupby("experiment_group")
    .agg(
        assigned_users=("customer_id", "count"),
        converted_users=("converted", "sum"),
        repeat_users=("repeat_customer", "sum"),
        total_night_orders=("night_orders", "sum"),
        gross_gmv=("gross_gmv", "sum"),
        net_gmv=("net_gmv", "sum"),
        delivery_fees=("delivery_fees", "sum"),
        total_margin=("contribution_margin", "sum")
    )
    .reset_index()
)

summary["conversion_pct"] = (
    100 * summary["converted_users"]
    / summary["assigned_users"]
)

summary["orders_per_user"] = (
    summary["total_night_orders"]
    / summary["assigned_users"]
)

summary["orders_per_converted_user"] = (
    summary["total_night_orders"]
    / summary["converted_users"]
)

summary["aov"] = (
    summary["gross_gmv"]
    / summary["total_night_orders"]
)

summary["margin_per_order"] = (
    summary["total_margin"]
    / summary["total_night_orders"]
)

summary["margin_per_user"] = (
    summary["total_margin"]
    / summary["assigned_users"]
)

summary["repeat_rate_pct"] = (
    100 * summary["repeat_users"]
    / summary["converted_users"]
)

print("\nEXPERIMENT GROUP SUMMARY")
print(summary.round(6).to_string(index=False))

control_users = users.loc[
    users["experiment_group"] == CONTROL
].copy()

treatment_users = users.loc[
    users["experiment_group"] == TREATMENT
].copy()

# 9. Conversion significance test

x1 = treatment_users["converted"].sum()
x0 = control_users["converted"].sum()

n1 = len(treatment_users)
n0 = len(control_users)

p1 = x1 / n1
p0 = x0 / n0

z_stat, conversion_p = proportions_ztest(
    [x1, x0],
    [n1, n0]
)

conversion_diff = p1 - p0

conversion_se = np.sqrt(
    p1 * (1 - p1) / n1
    + p0 * (1 - p0) / n0
)

conversion_low = (
    conversion_diff - 1.96 * conversion_se
)

conversion_high = (
    conversion_diff + 1.96 * conversion_se
)

tests = [{
    "metric": "Conversion rate (percentage points)",
    "control": p0 * 100,
    "treatment": p1 * 100,
    "difference": conversion_diff * 100,
    "ci_lower": conversion_low * 100,
    "ci_upper": conversion_high * 100,
    "p_value": conversion_p,
    "method": "Two-proportion z-test"
}]

# 10. Welch t-tests with 95% confidence intervals
# Customer is the unit of randomisation.

def welch_test(metric, label):

    a = treatment_users[metric].to_numpy(
        dtype=float
    )

    b = control_users[metric].to_numpy(
        dtype=float
    )

    result = stats.ttest_ind(
        a, b, equal_var=False
    )

    difference = a.mean() - b.mean()

    va = a.var(ddof=1) / len(a)
    vb = b.var(ddof=1) / len(b)

    se = np.sqrt(va + vb)

    df = (va + vb) ** 2 / (
        va ** 2 / (len(a) - 1)
        + vb ** 2 / (len(b) - 1)
    )

    critical = stats.t.ppf(0.975, df)

    return {
        "metric": label,
        "control": b.mean(),
        "treatment": a.mean(),
        "difference": difference,
        "ci_lower": difference - critical * se,
        "ci_upper": difference + critical * se,
        "p_value": result.pvalue,
        "method": "Welch t-test"
    }

tests.append(
    welch_test(
        "night_orders",
        "Night orders per assigned user"
    )
)

tests.append(
    welch_test(
        "contribution_margin",
        "Contribution margin per assigned user"
    )
)

# 11. Customer-level bootstrap for ratio metrics
# Resampling customers preserves the relationship
# between repeated orders from the same user.

def bootstrap_ratio(numerator, denominator,
                    label, iterations=2000):

    a = treatment_users[
        [numerator, denominator]
    ].to_numpy(dtype=float)

    b = control_users[
        [numerator, denominator]
    ].to_numpy(dtype=float)

    treatment_ratio = (
        a[:, 0].sum() / a[:, 1].sum()
    )

    control_ratio = (
        b[:, 0].sum() / b[:, 1].sum()
    )

    observed = treatment_ratio - control_ratio

    differences = []

    for _ in range(iterations):

        sa = a[rng.integers(
            0, len(a), len(a)
        )]

        sb = b[rng.integers(
            0, len(b), len(b)
        )]

        if (
            sa[:, 1].sum() == 0
            or sb[:, 1].sum() == 0
        ):
            continue

        difference = (
            sa[:, 0].sum() / sa[:, 1].sum()
            - sb[:, 0].sum() / sb[:, 1].sum()
        )

        differences.append(difference)

    differences = np.array(differences)

    low, high = np.percentile(
        differences, [2.5, 97.5]
    )

    # Approximate two-sided bootstrap p-value
    # using a centred null distribution.

    centred = differences - observed

    p_value = (
        1 + np.sum(
            np.abs(centred) >= abs(observed)
        )
    ) / (len(centred) + 1)

    return {
        "metric": label,
        "control": control_ratio,
        "treatment": treatment_ratio,
        "difference": observed,
        "ci_lower": low,
        "ci_upper": high,
        "p_value": p_value,
        "method": "Customer bootstrap"
    }

tests.append(
    bootstrap_ratio(
        "gross_gmv",
        "night_orders",
        "Average order value"
    )
)

tests.append(
    bootstrap_ratio(
        "contribution_margin",
        "night_orders",
        "Contribution margin per order"
    )
)

significance = pd.DataFrame(tests)

significance["significant_at_5pct"] = (
    significance["p_value"] < ALPHA
)

print("\nSTATISTICAL SIGNIFICANCE")
print(
    significance.round(6).to_string(index=False)
)

# 12. Overall order lift and confidence interval

control_rate = control_users["night_orders"].mean()

treatment_rate = (
    treatment_users["night_orders"].mean()
)

lift = (
    treatment_rate / control_rate - 1
) * 100

# Delta-method confidence interval for rate ratio

log_ratio = np.log(
    treatment_rate / control_rate
)

log_se = np.sqrt(
    treatment_users["night_orders"].var(ddof=1)
    / (n1 * treatment_rate ** 2)
    + control_users["night_orders"].var(ddof=1)
    / (n0 * control_rate ** 2)
)

lift_low = (
    np.exp(log_ratio - 1.96 * log_se) - 1
) * 100

lift_high = (
    np.exp(log_ratio + 1.96 * log_se) - 1
) * 100

print("\nOVERALL EXPERIMENT LIFT")
print("Control orders/user:", round(control_rate, 6))
print("Treatment orders/user:", round(treatment_rate, 6))
print("Relative lift (%):", round(lift, 2))

print(
    "95% lift confidence interval:",
    round(lift_low, 2),
    "to",
    round(lift_high, 2)
)

# 13. Weekly novelty effect

night["week"] = (
    (
        night["created_at_ist"].dt.normalize()
        - LAUNCH
    ).dt.days // 7
) + 1

weekly_counts = (
    night.groupby(
        ["week", "experiment_group"]
    )
    .size()
    .reset_index(name="night_orders")
)

weeks = pd.DataFrame({
    "week": range(
        1, int(night["week"].max()) + 1
    )
})

groups = pd.DataFrame({
    "experiment_group": [CONTROL, TREATMENT]
})

weekly = weeks.merge(groups, how="cross")

weekly = weekly.merge(
    weekly_counts,
    on=["week", "experiment_group"],
    how="left"
)

weekly["night_orders"] = (
    weekly["night_orders"].fillna(0)
)

weekly["assigned_users"] = (
    weekly["experiment_group"]
    .map(group_counts)
)

weekly["orders_per_user"] = (
    weekly["night_orders"]
    / weekly["assigned_users"]
)

weekly_lift = (
    weekly.pivot(
        index="week",
        columns="experiment_group",
        values="orders_per_user"
    )
    .reset_index()
)

weekly_lift["lift_pct"] = (
    weekly_lift[TREATMENT]
    / weekly_lift[CONTROL].replace(0, np.nan)
    - 1
) * 100

end_date = calendar["order_date"].max()

weekly_lift["week_start"] = (
    LAUNCH + pd.to_timedelta(
        (weekly_lift["week"] - 1) * 7,
        unit="D"
    )
)

weekly_lift["observed_days"] = (
    (end_date - weekly_lift["week_start"])
    .dt.days + 1
).clip(lower=0, upper=7)

weekly_lift["complete_week"] = (
    weekly_lift["observed_days"] == 7
)

print("\nWEEKLY NOVELTY EFFECT")
print(
   weekly_lift.round({
    "control": 6,
    "free_delivery": 6,
    "lift_pct": 6
}).to_string(index=False)
)

# 14. Incremental experiment economics

control_summary = summary.loc[
    summary["experiment_group"] == CONTROL
].iloc[0]

treatment_summary = summary.loc[
    summary["experiment_group"] == TREATMENT
].iloc[0]

incremental_orders = (
    treatment_rate - control_rate
) * n1

incremental_margin = (
    treatment_summary["margin_per_user"]
    - control_summary["margin_per_user"]
) * n1

incremental = pd.DataFrame([{
    "relative_order_lift_pct": lift,
    "lift_ci_lower": lift_low,
    "lift_ci_upper": lift_high,
    "estimated_incremental_orders":
        incremental_orders,
    "estimated_incremental_margin":
        incremental_margin
}])

print("\nINCREMENTAL EXPERIMENT ECONOMICS")
print(
    incremental.round(4).to_string(index=False)
)

# 15. Final validation

assert len(users) == 42000

assert summary["total_night_orders"].sum() == 29343

assert users["converted"].sum() == 8968

assert np.isclose(
    summary["total_margin"].sum(),
    night["contribution_margin"].sum()
    - zero_cost
)

assert np.isclose(
    summary["total_margin"].sum(),
    -751693.05,
    atol=0.1
)

assert np.isclose(lift, 14.85, atol=0.01)

print("\nAll M3 and M4 reconciliation checks passed")

# 16. Export results

summary.to_csv(
    REPORT / "experiment_summary.csv",
    index=False
)

significance.to_csv(
    REPORT / "experiment_significance.csv",
    index=False
)

balance.to_csv(
    REPORT / "experiment_balance.csv",
    index=False
)

city_balance_pct.to_csv(
    REPORT / "experiment_city_balance.csv"
)

weekly_lift.to_csv(
    REPORT / "experiment_weekly_lift.csv",
    index=False
)

incremental.to_csv(
    REPORT / "experiment_incremental_economics.csv",
    index=False
)

pd.DataFrame([{
    "srm_chi_square": srm_stat,
    "srm_p_value": srm_p,
    "city_balance_p_value": city_p
}]).to_csv(
    REPORT / "experiment_randomisation.csv",
    index=False
)

users.to_csv(
    CLEAN / "experiment_customer_metrics.csv",
    index=False
)

print("\n" + "=" * 65)
print("M4 - EXPERIMENT ANALYSIS COMPLETED")
print("=" * 65)
