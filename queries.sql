-- C1: Order distribution by city

SELECT
    c.city,
    COUNT(o.order_id) AS total_orders,
    ROUND(
        100.0 * SUM(o.within_10_min) / COUNT(o.order_id),
        1
    ) AS compliance_pct,
    ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes
FROM orders o
JOIN dark_stores ds
    ON o.store_id = ds.store_id
JOIN clusters c
    ON ds.cluster_id = c.cluster_id
GROUP BY c.city
ORDER BY c.city;

-- C2: Hourly delivery performance

SELECT
    order_hour,
    COUNT(order_id) AS total_orders,
    ROUND(
        100.0 * SUM(within_10_min) / COUNT(order_id),
        1
    ) AS compliance_pct,
    ROUND(AVG(delivery_minutes), 2) AS avg_delivery_minutes
FROM orders
GROUP BY order_hour
ORDER BY order_hour;

-- C3: Cluster-level delivery performance

SELECT
    c.cluster_name,
    c.city,
    COUNT(o.order_id) AS total_orders,
    ROUND(
        100.0 * SUM(o.within_10_min) / COUNT(o.order_id),
        1
    ) AS compliance_pct,
    ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes
FROM orders o
JOIN dark_stores ds
    ON o.store_id = ds.store_id
JOIN clusters c
    ON ds.cluster_id = c.cluster_id
GROUP BY c.cluster_id, c.cluster_name, c.city
ORDER BY c.cluster_name;

-- C4: Category-level delivery performance

SELECT
    cat.category_name,
    COUNT(o.order_id) AS total_orders,
    ROUND(
        100.0 * SUM(o.within_10_min) / COUNT(o.order_id),
        1
    ) AS compliance_pct,
    ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes
FROM orders o
JOIN categories cat
    ON o.category_id = cat.category_id
GROUP BY cat.category_id, cat.category_name
ORDER BY cat.category_name;

-- C5: Three worst-performing qualifying cells

WITH cell_stats AS (
    SELECT
        c.cluster_id,
        c.cluster_name,
        c.city,
        o.day_part,
        COUNT(o.order_id) AS total_orders,
        SUM(o.within_10_min) AS compliant_orders,
        ROUND(
            100.0 * SUM(o.within_10_min) / COUNT(o.order_id),
            1
        ) AS compliance_pct,
        SUM(CASE
            WHEN o.delivery_minutes > 10 THEN 1
            ELSE 0
        END) AS late_orders
    FROM orders o
    JOIN dark_stores ds
        ON o.store_id = ds.store_id
    JOIN clusters c
        ON ds.cluster_id = c.cluster_id
    GROUP BY
        c.cluster_id, c.cluster_name, c.city, o.day_part
    HAVING COUNT(o.order_id) >= 100
),
ranked_cells AS (
    SELECT
        *,
        RANK() OVER (ORDER BY compliance_pct ASC) AS bottleneck_rank
    FROM cell_stats
)
SELECT
    bottleneck_rank,
    cluster_name,
    city,
    day_part,
    total_orders,
    compliance_pct,
    late_orders
FROM ranked_cells
WHERE bottleneck_rank <= 3
ORDER BY bottleneck_rank;

-- C6: Worst-performing cluster in each city

WITH cluster_stats AS (
    SELECT
        c.cluster_id,
        c.cluster_name,
        c.city,
        COUNT(o.order_id) AS total_orders,
        ROUND(
            100.0 * SUM(o.within_10_min) / COUNT(o.order_id),
            1
        ) AS compliance_pct
    FROM orders o
    JOIN dark_stores ds
        ON o.store_id = ds.store_id
    JOIN clusters c
        ON ds.cluster_id = c.cluster_id
    GROUP BY
        c.cluster_id, c.cluster_name, c.city
),
ranked_clusters AS (
    SELECT
        *,
        RANK() OVER (
            PARTITION BY city
            ORDER BY compliance_pct ASC
        ) AS city_rank
    FROM cluster_stats
)
SELECT
    city,
    cluster_name,
    total_orders,
    compliance_pct
FROM ranked_clusters
WHERE city_rank = 1
ORDER BY city;

-- C7: Stores more than 20 percentage points below network compliance

WITH network_stats AS (
    SELECT
        100.0 * SUM(within_10_min) / COUNT(order_id)
        AS network_compliance
    FROM orders
),
store_stats AS (
    SELECT
        ds.store_id,
        ds.store_name,
        c.cluster_name,
        c.city,
        COUNT(o.order_id) AS total_orders,
        ROUND(
            100.0 * SUM(o.within_10_min) / COUNT(o.order_id),
            1
        ) AS compliance_pct
    FROM dark_stores ds
    JOIN clusters c
        ON ds.cluster_id = c.cluster_id
    JOIN orders o
        ON ds.store_id = o.store_id
    GROUP BY
        ds.store_id, ds.store_name, c.cluster_name, c.city
)
SELECT
    store_name,
    cluster_name,
    city,
    total_orders,
    compliance_pct,
    ROUND(
        (SELECT network_compliance FROM network_stats)
        - compliance_pct,
        1
    ) AS below_network_pp
FROM store_stats
WHERE compliance_pct <
    (SELECT network_compliance - 20 FROM network_stats)
ORDER BY below_network_pp DESC;

-- C8: Weekly compliance trend by city

SELECT
    c.city,
    o.order_week,
    COUNT(o.order_id) AS total_orders,
    ROUND(
        100.0 * SUM(o.within_10_min) / COUNT(o.order_id),
        1
    ) AS compliance_pct
FROM orders o
JOIN dark_stores ds
    ON o.store_id = ds.store_id
JOIN clusters c
    ON ds.cluster_id = c.cluster_id
GROUP BY c.city, o.order_week
ORDER BY c.city, o.order_week;

-- C9: Top 3 cells by late orders

WITH cell_late AS (
    SELECT
        c.cluster_id,
        c.cluster_name,
        c.city,
        o.day_part,
        COUNT(o.order_id) AS total_orders,
        SUM(
            CASE WHEN o.delivery_minutes > 10
            THEN 1 ELSE 0 END
        ) AS late_orders,
        SUM(
            CASE WHEN o.delivery_minutes > 10
            THEN o.order_value_inr ELSE 0 END
        ) AS late_order_value
    FROM orders o
    JOIN dark_stores ds
        ON o.store_id = ds.store_id
    JOIN clusters c
        ON ds.cluster_id = c.cluster_id
    GROUP BY
        c.cluster_id, c.cluster_name, c.city, o.day_part
),
ranked_cells AS (
    SELECT
        *,
        RANK() OVER (ORDER BY late_orders DESC) AS late_rank
    FROM cell_late
),
network_late AS (
    SELECT SUM(
        CASE WHEN delivery_minutes > 10
        THEN 1 ELSE 0 END
    ) AS total_late_orders
    FROM orders
)
SELECT
    r.late_rank,
    r.cluster_name,
    r.city,
    r.day_part,
    r.total_orders,
    r.late_orders,
    ROUND(
        100.0 * r.late_orders / n.total_late_orders,
        1
    ) AS share_of_all_late_pct,
    r.late_order_value
FROM ranked_cells r
CROSS JOIN network_late n
WHERE r.late_rank <= 3
ORDER BY r.late_rank;

-- C9b: Total late orders in the network

SELECT
    COUNT(order_id) AS total_orders,
    SUM(
        CASE
            WHEN delivery_minutes > 10 THEN 1
            ELSE 0
        END
    ) AS total_late_orders,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN delivery_minutes > 10 THEN 1
                ELSE 0
            END
        ) / COUNT(order_id),
        1
    ) AS late_order_percentage
FROM orders;

-- C10: Create a composite index

CREATE INDEX idx_orders_store_hour
ON orders (store_id, order_hour);

-- C10b: Check index usage

EXPLAIN
SELECT *
FROM orders
WHERE store_id = 5
AND order_hour = 18;