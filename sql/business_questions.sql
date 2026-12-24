
-- ZIP P TO NIGHT OWL
-- M3: 12 Mandatory Business Questions
-- All financial amounts are in INR.

-- Q1
-- Total delivered orders after cleaning (all 16 weeks)

SELECT COUNT(*) AS total_delivered_orders
FROM cleaned_orders;


-- Q2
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


-- Q3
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


-- Q4
-- Average order value (gross GMV)

SELECT
    hour_band,
    COUNT(*) AS total_orders,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM economics
GROUP BY hour_band
ORDER BY hour_band;


-- Q5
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


-- Q6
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


-- Q7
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


-- Q8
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


-- Q9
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


-- Q10
-- Total duplicate order rows removed

SELECT
    CAST(value AS BIGINT) AS duplicates_removed
FROM audit
WHERE metric = 'Total duplicates removed';


-- Q11
-- Raw UTC timestamp rows

SELECT
    CAST(value AS BIGINT) AS raw_utc_rows
FROM audit
WHERE metric = 'Raw UTC rows';


-- Q12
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
