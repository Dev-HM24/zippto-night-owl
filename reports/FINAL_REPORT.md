# ZIPPTO | NIGHT OWL

## Profitability, Customer Behaviour and Experiment Analysis

**Competition:** India AI Open 2026

**Track:** Data Analyst (Gen AI) — Build

**Dataset:** Zippto Night Owl v1.1

**Observation period:** 3 August – 22 November 2026

**Post-launch analysis:** 28 September – 22 November 2026

---

## Executive Summary

This project evaluates the financial sustainability of
Zippto's night delivery operations and the effectiveness
of its randomised free-delivery experiment.

### Key Findings

| Metric | Result |
|---|---:|
| Raw transaction rows | 340,249 |
| Clean delivered orders | 316,981 |
| Post-launch delivered orders | 173,726 |
| Night orders | 29,343 |
| Night order share | 16.89% |
| Night gross GMV | ₹1.39 crore |
| Night contribution margin | −₹7,14,893.05 |
| Night margin per order | −₹24.36 |
| Night repeat rate | 85.72% |
| Night on-time delivery | 80.31% |
| Free-delivery frequency lift | 14.85% |
| Estimated incremental promotion margin | −₹4,09,887.32 |

### Executive Recommendation

Discontinue blanket free night delivery and evaluate
targeted, city-specific operational improvements.

Prioritise sustainable contribution profitability
rather than subsidised order volume.

---

## Table of Contents

1. M1 — Data Quality
2. M2 — Unit Economics
3. M3 — Business Questions and SQL
4. M4 — Experiment Analysis
5. M5 — Interactive Dashboard
6. M6 — CFO Decision Memo
7. M7 — AI Judgment and Verification

---


# M1 – Data Quality and Cleaning

## Objective

Prepare a reliable dataset for evaluating Zippto's Night Owl delivery service and free-delivery experiment.

## Data Cleaning Results

| Metric | Count |
|---|---:|
| Original records | 340,249 |
| Exact duplicates removed | 1,133 |
| Cross-system duplicates removed | 2,569 |
| Total duplicates removed | 3,702 |
| Raw UTC timestamps | 102,224 |
| City names corrected after exact deduplication | 102,281 |
| Unique test orders removed | 900 |
| Final clean transactions | 335,647 |
| Delivered orders | 316,981 |
| Refund records | 10,005 |
| Cancelled orders | 8,661 |

## Cleaning Methodology

1. Removed exact duplicate records.
2. Standardised city names into Bengaluru, Mumbai, Gurugram and Hyderabad.
3. Converted UTC timestamps into IST while preserving existing local timestamps.
4. Removed cross-system duplicate transactions after timestamp and city normalisation.
5. Excluded test orders.
6. Linked negative refund records to their original delivered orders.
7. Calculated net GMV after refunds.
8. Created hour bands, launch-period indicators, weekly indicators and on-time delivery flags.

## Validation

- Invalid timestamps: 0
- Conflicting order IDs: 0
- Unmatched refunds: 0
- Negative net GMV orders: 0
- Unique cities: 4
- Refund matching rate: 100%

Row reconciliation:

340,249 − 3,702 − 900 = 335,647

## AI-Assisted Verification

The initial AI-generated city mapping failed to recognise BLR and Hyd. Manual inspection of the program output identified 20,524 affected records after exact deduplication. The mapping was corrected and the final execution confirmed exactly four standardised cities.

## Conclusion

The cleaned dataset contains 316,981 unique delivered orders and is ready for unit economics, business question analysis and experiment evaluation.



---



# M2 — Unit Economics and Profitability Analysis

## 1. Objective

Evaluate the financial viability of Zippto's night delivery operations and compare contribution margins across cities and operating periods.

## 2. Methodology

- Analysis period: 28 September to 22 November 2026.
- Night hours: 00:00–04:00 IST.
- Delivered orders only, with linked refunds incorporated.
- Gross margin on goods: 22%.
- Packaging cost: ₹7 per order.
- Rider cost: Based on the supplied hourly cost schedule.
- Night store operating cost: ₹2,300 per enabled store per night.

### Financial formulas

- Net GMV = Gross GMV − Refunded GMV
- Net Revenue = 0.22 × (Net GMV − Discount) + Delivery Fee
- Contribution Margin = Net Revenue − Rider Cost − Packaging Cost − Night Store Cost
- Contribution Margin per Order = Total Contribution Margin / Delivered Orders

Refunds are attributed to their original delivered orders. The revenue calculation applies the supplied gross-margin rate to refund-adjusted GMV after discounts.

## 3. Day versus night performance

| Metric | Day | Night |
|---|---:|---:|
| Delivered orders | 144,383 | 29,343 |
| Gross GMV | ₹8,30,63,651.18 | ₹1,39,40,154.26 |
| Net GMV | ₹8,15,59,868.43 | ₹1,35,61,155.98 |
| Net revenue | ₹1,97,36,432.55 | ₹32,53,201.95 |
| Rider cost | ₹50,26,270 | ₹17,01,894 |
| Packaging cost | ₹10,10,681 | ₹2,05,401 |
| Night store cost | ₹0 | ₹20,60,800 |
| Contribution margin | ₹1,36,99,481.55 | −₹7,14,893.05 |
| Margin per order | ₹94.88 | −₹24.36 |

## 4. City-level night profitability

| City | Night orders | Contribution margin | Margin/order |
|---|---:|---:|---:|
| Bengaluru | 10,070 | −₹47,252.86 | −₹4.69 |
| Mumbai | 8,973 | −₹1,10,717.87 | −₹12.34 |
| Gurugram | 5,239 | −₹2,80,221.90 | −₹53.49 |
| Hyderabad | 5,061 | −₹2,76,700.42 | −₹54.67 |

All four cities have negative night contribution margins. Bengaluru is closest to break-even, while Hyderabad has the largest loss per night order.

## 5. Store-night cost reconciliation

- Night-enabled stores: 16
- Operating nights: 56
- Total store-nights: 896
- Zero-order store-nights: 0
- Cost per store-night: ₹2,300
- Expected operating cost: ₹20,60,800
- Actual allocated operating cost: ₹20,60,800
- Zero-order operating cost: ₹0
- Reconciliation difference: ₹0

The operating calendar explicitly includes every eligible store-night, including those with no orders. No zero-order store-nights were observed within the corrected analysis period.

Refund transactions recorded on 23 November were linked to their original orders without extending the operating calendar beyond the defined observation period.

## 6. Key findings

1. Night orders represent 16.89% of post-launch delivered orders.
2. Day operations generate positive contribution margins of ₹94.88 per order.
3. Night operations lose ₹24.36 per order.
4. Bengaluru is the closest city to night contribution break-even.
5. Hyderabad and Gurugram require significant operational improvement.
6. Total night contribution loss is ₹7.15 lakh.
7. Store operating costs reconcile fully with the defined operating calendar.

## 7. Business recommendation

Prioritise financially sustainable night operations in Bengaluru and Mumbai. Review store coverage, operating hours and promotional spending in Hyderabad and Gurugram.

Allocated operating costs should not be interpreted as immediately avoidable costs without further operational assessment.

## 8. Reproducibility

Analysis script: `analysis/unit_economics.py`

Supporting outputs:

- `reports/unit_economics_by_city.csv`
- `reports/day_vs_night_economics.csv`
- `data/cleaned/store_night_calendar.csv`
- `data/cleaned/orders_with_economics.csv`

## 9. Conclusion

Night delivery demonstrates meaningful customer demand but remains contribution-negative under the supplied financial model. Operational efficiency and promotional discipline are necessary before further expansion.



---



# M3 - Business Questions and SQL Answers

All financial amounts are in INR.

Post-launch analysis starts on 28 September 2026, 00:00 IST.

Refunds are attributed to their original delivered orders.

## Q1. How many delivered orders are there after cleaning (all 16 weeks)?

### Answer

| total_delivered_orders |
| --- |
| 316981 |

### SQL Query

```sql
-- Total delivered orders after cleaning (all 16 weeks)

SELECT COUNT(*) AS total_delivered_orders
FROM cleaned_orders;
```

## Q2. What is the net GMV by city since launch? Rank the cities.

### Answer

| city_rank | city | gross_gmv | refunds | net_gmv |
| --- | --- | --- | --- | --- |
| 1 | Bengaluru | 32768928.7 | 645156.96 | 32123771.74 |
| 2 | Mumbai | 29750190.0 | 586162.51 | 29164027.49 |
| 3 | Gurugram | 17351666.92 | 334294.26 | 17017372.66 |
| 4 | Hyderabad | 17133019.82 | 317167.3 | 16815852.52 |

### SQL Query

```sql
-- Net GMV by city since launch, ranked

SELECT
    RANK() OVER (
        ORDER BY SUM(net_gmv) DESC
    ) AS city_rank,
    city,
    ROUND(SUM(gmv), 2) AS gross_gmv,
    ROUND(SUM(refund_amount), 2) AS refunds,
    ROUND(SUM(net_gmv), 2) AS net_gmv
FROM economics
GROUP BY city
ORDER BY city_rank;
```

## Q3. What share of orders since launch are night orders (%)?

### Answer

| total_orders | night_orders | night_order_share_pct |
| --- | --- | --- |
| 173726 | 29343 | 16.89 |

### SQL Query

```sql
-- Percentage of orders placed at night

SELECT
    COUNT(*) AS total_orders,
    COUNT(*) FILTER (
        WHERE hour_band = 'Night'
    ) AS night_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE hour_band = 'Night'
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS night_order_share_pct
FROM economics;
```

## Q4. What is the average order value (GMV) of night and day orders?

### Answer

| hour_band | total_orders | average_order_value |
| --- | --- | --- |
| Day | 144383 | 575.3 |
| Night | 29343 | 475.08 |

### SQL Query

```sql
-- Average order value (gross GMV)

SELECT
    hour_band,
    COUNT(*) AS total_orders,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM economics
GROUP BY hour_band
ORDER BY hour_band;
```

## Q5. What is the on-time delivery percentage for night and day orders?

### Answer

| hour_band | total_orders | on_time_orders | on_time_pct |
| --- | --- | --- | --- |
| Day | 144383 | 96136 | 66.58 |
| Night | 29343 | 23566 | 80.31 |

### SQL Query

```sql
-- On-time delivery percentage

SELECT
    hour_band,
    COUNT(*) AS total_orders,
    COUNT(*) FILTER (
        WHERE delivered_minutes <= promised_minutes
    ) AS on_time_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE delivered_minutes <= promised_minutes
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS on_time_pct
FROM economics
GROUP BY hour_band
ORDER BY hour_band;
```

## Q6. What is the contribution margin per order for night and day orders?

### Answer

| hour_band | total_orders | total_contribution_margin | margin_per_order |
| --- | --- | --- | --- |
| Day | 144383 | 13699481.55 | 94.88 |
| Night | 29343 | -714893.05 | -24.36 |

### SQL Query

```sql
-- Contribution margin per order
-- Includes zero-order store-night costs

WITH order_margin AS (
    SELECT
        hour_band,
        COUNT(*) AS total_orders,
        SUM(contribution_margin) AS margin
    FROM economics
    GROUP BY hour_band
),
zero_cost AS (
    SELECT
        SUM(zero_order_cost) AS cost
    FROM store_nights
)
SELECT
    hour_band,
    total_orders,
    ROUND(
        margin -
        CASE
            WHEN hour_band = 'Night'
            THEN COALESCE(cost, 0)
            ELSE 0
        END,
        2
    ) AS total_contribution_margin,
    ROUND(
        (
            margin -
            CASE
                WHEN hour_band = 'Night'
                THEN COALESCE(cost, 0)
                ELSE 0
            END
        ) / NULLIF(total_orders, 0),
        2
    ) AS margin_per_order
FROM order_margin
CROSS JOIN zero_cost
ORDER BY hour_band;
```

## Q7. Which city has the most negative contribution margin per night order?

### Answer

| city | night_orders | total_contribution_margin | margin_per_order |
| --- | --- | --- | --- |
| Hyderabad | 5061 | -276700.42 | -54.67 |

### SQL Query

```sql
-- City with the worst night margin per order

WITH city_margin AS (
    SELECT
        city,
        COUNT(*) AS night_orders,
        SUM(contribution_margin) AS margin
    FROM economics
    WHERE hour_band = 'Night'
    GROUP BY city
),
zero_cost AS (
    SELECT
        city,
        SUM(zero_order_cost) AS cost
    FROM store_nights
    GROUP BY city
)
SELECT
    c.city,
    c.night_orders,
    ROUND(
        c.margin - COALESCE(z.cost, 0),
        2
    ) AS total_contribution_margin,
    ROUND(
        (c.margin - COALESCE(z.cost, 0))
        / NULLIF(c.night_orders, 0),
        2
    ) AS margin_per_order
FROM city_margin c
LEFT JOIN zero_cost z
    ON c.city = z.city
ORDER BY margin_per_order ASC
LIMIT 1;
```

## Q8. What is the night repeat rate?

### Answer

| night_customers | repeat_customers | night_repeat_rate_pct |
| --- | --- | --- |
| 8968 | 7687 | 85.72 |

### SQL Query

```sql
-- Night repeat customer rate

WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM economics
    WHERE hour_band = 'Night'
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS night_customers,
    COUNT(*) FILTER (
        WHERE night_orders >= 2
    ) AS repeat_customers,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE night_orders >= 2
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS night_repeat_rate_pct
FROM customer_orders;
```

## Q9. What is the refund rate for night and day orders?

### Answer

| hour_band | gross_gmv | refunded_gmv | refund_rate_pct |
| --- | --- | --- | --- |
| Day | 83063651.18 | 1503782.75 | 1.81 |
| Night | 13940154.26 | 378998.28 | 2.72 |

### SQL Query

```sql
-- Refund GMV as percentage of gross GMV

SELECT
    hour_band,
    ROUND(SUM(gmv), 2) AS gross_gmv,
    ROUND(SUM(refund_amount), 2) AS refunded_gmv,
    ROUND(
        100.0 * SUM(refund_amount)
        / NULLIF(SUM(gmv), 0),
        2
    ) AS refund_rate_pct
FROM economics
GROUP BY hour_band
ORDER BY hour_band;
```

## Q10. How many duplicate order rows were removed?

### Answer

| duplicates_removed |
| --- |
| 3702 |

### SQL Query

```sql
-- Total duplicate order rows removed

SELECT
    CAST(value AS BIGINT) AS duplicates_removed
FROM audit
WHERE metric = 'Total duplicates removed';
```

## Q11. How many raw rows have timestamps stamped in UTC?

### Answer

| raw_utc_rows |
| --- |
| 102224 |

### SQL Query

```sql
-- Raw UTC timestamp rows

SELECT
    CAST(value AS BIGINT) AS raw_utc_rows
FROM audit
WHERE metric = 'Raw UTC rows';
```

## Q12. How many night orders per assigned user did each experiment group place, and what is the percentage lift?

### Answer

| experiment_group | assigned_users | total_night_orders | night_orders_per_assigned_user | lift_vs_control_pct |
| --- | --- | --- | --- | --- |
| control | 20902 | 13589.0 | 0.650129 | 0.0 |
| free_delivery | 21098 | 15754.0 | 0.746706 | 14.85 |

### SQL Query

```sql
-- Night orders per assigned user and experiment lift
-- Includes assigned users with zero orders

WITH customer_night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM economics
    WHERE hour_band = 'Night'
    GROUP BY customer_id
),
group_metrics AS (
    SELECT
        e.experiment_group,
        COUNT(*) AS assigned_users,
        SUM(
            COALESCE(n.night_orders, 0)
        ) AS total_night_orders,
        AVG(
            COALESCE(n.night_orders, 0)
        ) AS orders_per_user
    FROM experiment e
    LEFT JOIN customer_night_orders n
        ON e.customer_id = n.customer_id
    GROUP BY e.experiment_group
),
control_metric AS (
    SELECT orders_per_user AS control_rate
    FROM group_metrics
    WHERE experiment_group = 'control'
)
SELECT
    experiment_group,
    assigned_users,
    total_night_orders,
    ROUND(orders_per_user, 6)
        AS night_orders_per_assigned_user,
    ROUND(
        100.0 * (
            orders_per_user /
            NULLIF(control_rate, 0) - 1
        ),
        2
    ) AS lift_vs_control_pct
FROM group_metrics
CROSS JOIN control_metric
ORDER BY experiment_group;
```



---



# M4 — Randomised Free-Delivery Experiment

## 1. Objective

Determine whether free night delivery increases customer adoption, order frequency and sustainable contribution profitability.

## 2. Experiment design

- Total assigned customers: 42,000
- Control group: 20,902
- Free-delivery group: 21,098
- Experiment duration: 8 weeks
- Analysis period: 28 September to 22 November 2026
- Analysis approach: Intention-to-treat
- Significance threshold: 5%
- Confidence level: 95%

All assigned customers are included in user-level calculations, including customers who placed no night orders.

## 3. Randomisation validation

| Validation | p-value | Interpretation |
|---|---:|---|
| Sample ratio mismatch | 0.3389 | No significant mismatch detected |
| City distribution balance | 0.4925 | No significant imbalance detected |
| Pre-launch order frequency | 0.8257 | No significant difference detected |
| Pre-launch GMV | 0.5337 | No significant difference detected |

The observed balance checks support the validity of the randomised assignment, although they cannot establish balance on every unobserved characteristic.

## 4. Experiment performance

| Metric | Control | Free delivery |
|---|---:|---:|
| Assigned users | 20,902 | 21,098 |
| Converted users | 4,426 | 4,542 |
| Night orders | 13,589 | 15,754 |
| Conversion rate | 21.18% | 21.53% |
| Orders per assigned user | 0.6501 | 0.7467 |
| Orders per converted user | 3.07 | 3.47 |
| Average order value | ₹474.54 | ₹475.54 |
| Repeat rate among converted users | 83.26% | 88.11% |
| Delivery fee revenue | ₹3,39,725 | ₹0 |
| Total contribution margin | −₹1,51,791.18 | −₹5,63,101.87 |
| Margin per order | −₹11.17 | −₹35.74 |
| Margin per assigned user | −₹7.26 | −₹26.69 |

Relative lift in night orders per assigned user: 14.85%.

95% confidence interval for relative lift: 10.09% to 19.83%.

## 5. Statistical significance

| Metric | Treatment difference | 95% confidence interval | p-value | Significant |
|---|---:|---|---:|---|
| Conversion rate | +0.353 percentage points | −0.431 to +1.137 | 0.3773 | No |
| Orders per assigned user | +0.0966 | +0.0670 to +0.1262 | <0.000001 | Yes |
| Average order value | +₹0.99 | −₹4.04 to +₹6.28 | 0.7136 | No |
| Margin per assigned user | −₹19.43 | −₹20.81 to −₹18.05 | <0.000001 | Yes |
| Margin per order | −₹24.57 | −₹26.15 to −₹22.96 | 0.0005 | Yes |

Statistical methods:

- Two-proportion z-test for conversion.
- Welch's t-test for orders and contribution margin per assigned user.
- Customer-level bootstrap for average order value and contribution margin per order.
- Bootstrap iterations: 2,000.
- Random seed: 42.

Reported significance tests are not adjusted for multiple comparisons.

## 6. Weekly novelty effect

| Week | Relative frequency lift |
|---|---:|
| 1 | 36.57% |
| 2 | 27.19% |
| 3 | 12.05% |
| 4 | 14.42% |
| 5 | 10.19% |
| 6 | 12.51% |
| 7 | 7.47% |
| 8 | −0.03% |

The observed promotional lift declined substantially over the experiment period. By week eight, the treatment and control groups generated almost identical order frequency per assigned user.

This pattern is consistent with a novelty effect but is descriptive rather than a formal statistical test of treatment-effect decay.

## 7. Incremental economics

- Estimated incremental night orders: 2,038
- Estimated incremental contribution margin: −₹4,09,887.32
- Contribution margin difference per assigned user: −₹19.43

Incremental estimates compare treatment performance against the control group's per-user performance, scaled to the treatment population.

The free-delivery promotion generated additional order volume but substantially reduced contribution profitability.

## 8. Financial reconciliation

- Control contribution margin: −₹1,51,791.18
- Treatment contribution margin: −₹5,63,101.87
- Combined night contribution margin: −₹7,14,893.05

Combined experiment contribution reconciles with the corrected M2 unit economics analysis.

The corrected operating calendar contains 896 store-nights, with total operating costs of ₹20,60,800 and no zero-order store-nights.

## 9. Limitations

- The eight-week experiment cannot establish long-term customer retention.
- Weekly lift patterns are descriptive.
- Repeat rates among converted users are conditional metrics and should not be interpreted as causal treatment effects.
- Statistical significance does not imply financial viability.
- Allocated store costs do not necessarily represent immediately avoidable expenses.

## 10. Recommendation

Discontinue blanket free night delivery.

Evaluate targeted promotions and operational improvements that can increase order frequency without sacrificing contribution profitability.

## 11. Reproducibility

Analysis script: `analysis/experiment_analysis.py`

Supporting outputs:

- `reports/experiment_summary.csv`
- `reports/experiment_significance.csv`
- `reports/experiment_balance.csv`
- `reports/experiment_city_balance.csv`
- `reports/experiment_weekly_lift.csv`
- `reports/experiment_incremental_economics.csv`
- `reports/experiment_randomisation.csv`

## 12. Conclusion

The experiment provides statistically significant evidence that free delivery increases night order frequency. However, the promotion reduces contribution profitability, and its observed frequency advantage declines over time.

The current evidence does not justify continuing blanket free night delivery.



---



# M5 — Interactive Business Intelligence Dashboard

## 1. Objective

Develop an interactive dashboard that enables business stakeholders to evaluate night delivery performance, contribution profitability, customer behaviour and experimental outcomes.

## 2. Technology stack

- Python
- Streamlit
- Plotly
- Pandas
- Precomputed aggregate datasets

## 3. Dashboard architecture

The dashboard consists of six analytical sections:

| Section | Purpose |
|---|---|
| Executive Overview | Core business KPIs and executive findings |
| Unit Economics | Revenue, costs and contribution profitability |
| City Performance | Geographic comparisons and city-level drill-down |
| Experiment Analysis | Treatment effects, statistical significance and weekly lift |
| Customer Behaviour | Repeat purchasing, order value and delivery performance |
| Data Quality | Cleaning audit and transaction reconciliation |

## 4. Key performance indicators

| KPI | Post-launch night performance |
|---|---:|
| Delivered orders | 29,343 |
| Gross GMV | ₹1,39,40,154.26 |
| Average order value | ₹475.08 |
| Contribution margin per order | −₹24.36 |
| Repeat customer rate | 85.72% |
| On-time delivery rate | 80.31% |
| Total contribution margin | −₹7,14,893.05 |

## 5. Interactive filters

The dashboard supports filtering by:

- City
- Day or night operating period
- Week since launch
- Experiment assignment group

Financial and customer behaviour visualisations respond to the selected filters. Full-study experiment results and data quality audit sections retain their original analytical scope.

## 6. Public data protection

The dashboard uses aggregate-only public datasets.

- Financial aggregate records: 128
- Precomputed repeat-rate combinations: 405
- Customer identifiers: None in the public dashboard tables

Repeat rates are calculated before aggregation to avoid double-counting customers across reporting dimensions.

## 7. Validation

Dashboard metrics were reconciled against the corrected unit economics, business questions and experiment analysis outputs.

The aggregate preparation process includes checks for order counts, contribution margin, operating costs and repeat-customer totals.

## 8. Implementation

Application entry point: `app.py`

Data preparation: `analysis/prepare_public_dashboard.py`

Public datasets:

- `dashboard_data/public_metrics.csv`
- `dashboard_data/public_repeat_rates.csv`

Deployment platform: Streamlit Community Cloud (planned; public URL pending verification).

## 9. Conclusion

The dashboard provides an interactive decision-support interface for evaluating the financial sustainability and customer performance of Zippto's night delivery operations.



---



# ZIPPTO | NIGHT OWL
### CFO Decision Memorandum

**To:** Chief Financial Officer, Zippto  
**From:** Data Analytics Team  
**Subject:** Night Delivery Profitability and Free-Delivery Experiment  
**Analysis period:** 28 September – 22 November 2026

### 1. Executive decision

**Discontinue blanket free night delivery and restructure night operations through targeted, city-specific profitability initiatives.**

Night delivery demonstrates customer demand and strong service performance. However, its current operating economics and promotional strategy are financially unsustainable.

### 2. Three evidence-backed findings

**Finding 1 — Night delivery is loss-making.**

Across 29,343 delivered night orders, the business generated ₹1.39 crore in gross GMV but incurred a contribution loss of ₹7.15 lakh.

Contribution margin per order was −₹24.36 at night compared with +₹94.88 during daytime operations.

**Finding 2 — Free delivery increases frequency but destroys contribution value.**

The randomised experiment involving 42,000 assigned customers produced a statistically significant 14.85% increase in night order frequency, with a 95% confidence interval of 10.09%–19.83%.

However, the treatment generated an estimated 2,038 incremental orders at an incremental contribution loss of ₹4.10 lakh. Free-delivery customers generated a margin of −₹35.74 per order compared with −₹11.17 for control customers.

**Finding 3 — Promotional effectiveness declines over time.**

The observed frequency lift decreased from 36.57% in week one to −0.03% in week eight. Conversion and average order value improvements were not statistically significant.

Although the overall night repeat rate was 85.72%, this does not establish that free delivery creates a sustainable customer habit.

### 3. Recommended actions

| Priority | Action |
|---|---|
| Immediate | Discontinue blanket free night delivery. |
| High | Prioritise operational improvements in Bengaluru and Mumbai, where losses per order are ₹4.69 and ₹12.34 respectively. |
| High | Review operating hours and store coverage in Hyderabad and Gurugram, where losses per order exceed ₹53. |
| Next 30 days | Evaluate targeted incentives and operational cost reductions against a contribution-margin break-even target. |

### 4. Risks and limitations

- Removing free delivery may reduce order frequency and customer engagement.
- The eight-week post-launch observation period cannot establish long-term retention.
- Allocated store costs do not necessarily represent immediately avoidable costs.
- The analysis measures contribution margin under the supplied cost model, not complete corporate profitability.

### 5. Success criteria

Monitor contribution margin per order, total contribution margin, order frequency, repeat rate and on-time delivery. Require evidence of sustainable profitability before expanding night operations or reinstating broad promotional subsidies.

**Final recommendation:** Retain night delivery selectively while prioritising profitable growth over subsidised order volume.



---



# ZIPPTO | NIGHT OWL
## M7 — AI Judgment and Verification

### 1. Purpose of AI usage

Generative AI (ChatGPT) was used as an analytical and development assistant throughout the project. Its role was to accelerate implementation, assist with statistical methodology, generate code, support debugging and improve the presentation of business findings.

AI-generated outputs were treated as provisional until verified against the supplied dataset, business definitions and financial reconciliation checks.

### 2. Where AI was used

| Project milestone | AI assistance | Verification method |
|---|---|---|
| M1 — Data quality | Python cleaning scripts, timestamp conversion and duplicate detection | Inspection of raw records, unique values and row-count reconciliation |
| M2 — Unit economics | Financial formulas and operating cost allocation | Cost-sheet comparison and store-night reconciliation |
| M3 — Business questions | DuckDB SQL query generation | Cross-validation against Python-generated summaries |
| M4 — Experiment analysis | Statistical tests, confidence intervals and experiment methodology | Assignment checks, group totals and financial reconciliation |
| M5 — Dashboard | Streamlit implementation, visualisation and aggregate data preparation | KPI comparison, filter testing and data validation |
| M6 — CFO memo | Business interpretation and recommendation drafting | Comparison against corrected financial and statistical results |

### 3. Genuine AI error 1 — Incomplete city-name normalisation

**Problem**

The initial AI-generated city mapping did not include all abbreviated city names present in the dataset.

Specifically, it missed:

- BLR — Bengaluru
- Hyd — Hyderabad

**Detection**

Inspection of unique city values after the initial cleaning stage identified 11,495 BLR records and 9,029 Hyd records that remained unstandardised.

**Correction**

The city mapping was expanded to include the missing aliases. The cleaning process was rerun, producing four standardised city names.

**Impact**

The correction prevented fragmented city-level reporting and inaccurate geographical profitability comparisons.

**Lesson**

AI-generated cleaning rules must be validated against actual categorical values rather than assumed naming conventions.

### 4. Genuine AI error 2 — Incorrect operating-period boundary

**Problem**

The initial AI-generated unit economics script used the latest transaction timestamp to determine the end of the operating period.

The original implementation was:

```python
end_date = (
    transactions["created_at_ist"]
    .max()
    .normalize()
)
```

This incorrectly extended the operating calendar to 23 November 2026.

**Detection**

A manual investigation grouped transaction timestamps by status and inspected zero-order store-nights.

The investigation established that:

- Delivered orders ended on 22 November 2026.
- Cancelled orders ended on 22 November 2026.
- There were 36 refund transactions on 23 November.
- All 16 zero-order store-nights occurred on 23 November.

The late refund transactions did not establish an additional operating day within the defined 16-week observation period.

**Correction**

The operating-period boundary was explicitly defined as:

```python
end_date = pd.Timestamp("2026-11-22")
```

Linked refunds were retained in the financial analysis.

**Financial impact**

| Metric | Before correction | After correction |
|---|---:|---:|
| Operating nights | 57 | 56 |
| Store-nights | 912 | 896 |
| Zero-order store-nights | 16 | 0 |
| Total store cost | ₹20,97,600 | ₹20,60,800 |
| Night contribution margin | −₹7,51,693.05 | −₹7,14,893.05 |
| Night margin per order | −₹25.62 | −₹24.36 |

The incorrect additional operating cost was:

16 stores × ₹2,300 × 1 night = ₹36,800.

After correction, the unit economics, SQL answers, experiment analysis and dashboard data were regenerated. All reconciliation checks passed.

**Lesson**

AI-generated financial logic can execute successfully while still containing incorrect business assumptions. Financial calculations require validation against the observation period and transaction semantics.

### 5. Verification framework

The following controls were applied:

- Raw-to-clean transaction reconciliation.
- Duplicate order identification and removal.
- City-name standardisation checks.
- UTC-to-IST timestamp validation.
- Refund-to-original-order reconciliation.
- Store operating cost reconciliation.
- Independent SQL and Python result comparisons.
- Experiment assignment and sample ratio mismatch checks.
- Statistical significance and confidence interval calculations.
- Dashboard KPI reconciliation against validated analytical outputs.

### 6. Responsible AI and public data protection

The initial dashboard preparation generated pseudonymised customer-level records. Before public deployment, an aggregate-only dataset was prepared to reduce privacy risks.

The public dashboard data contains 128 financial aggregate rows and 405 precomputed filter combinations for repeat-rate analysis. Customer identifiers are not included in these public tables.

AI-assisted interpretations also distinguish statistical significance from business significance and descriptive novelty decay from proven long-term habit formation.

### 7. Human judgment and final accountability

The final business recommendation was based on verified financial results and experimental evidence rather than AI-generated conclusions alone.

Although free delivery increased night order frequency by 14.85%, it generated an estimated incremental contribution loss of ₹4.10 lakh. The observed frequency lift also declined to approximately zero by week eight.

These findings support discontinuing blanket free delivery and evaluating targeted, financially sustainable night operations.

### 8. Conclusion

Generative AI accelerated analytical development, but human verification remained essential.

The identification and correction of two genuine AI-generated errors demonstrate the importance of independent validation, financial reconciliation and responsible analytical judgment.

AI was used as a productivity tool, not as a substitute for evidence or accountability.



---




## Reproducibility and Supporting Evidence

All analytical scripts, SQL queries and supporting
aggregate outputs are maintained in the project repository.

**GitHub Repository:**
https://github.com/Dev-HM24/zippto-night-owl

**Dashboard:** Public deployment pending.

## Final Conclusion

Night delivery demonstrates meaningful customer demand
and strong delivery performance. However, negative
contribution margins and declining promotional lift
highlight the need for financially sustainable operations.

The recommendation is supported by cleaned transaction
data, reproducible SQL queries, financial reconciliation
and randomised experiment analysis.
