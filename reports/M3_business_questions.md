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
