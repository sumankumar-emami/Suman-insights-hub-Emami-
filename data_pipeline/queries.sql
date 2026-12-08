-- Q1. Total net value and total quantity.
SELECT
    ROUND(SUM(net_value), 2) AS total_net_value,
    SUM(qty) AS total_quantity
FROM sales;

-- Q2. Net value by region and percentage of total net value.
SELECT
    region,
    ROUND(SUM(net_value), 2) AS net_value,
    ROUND(
        100.0 * SUM(net_value) / NULLIF((SELECT SUM(net_value) FROM sales), 0),
        2
    ) AS percentage_share
FROM sales
GROUP BY region
ORDER BY net_value DESC;

-- Q3. Top five SKUs by net value.
SELECT
    sku_code,
    sku_name,
    ROUND(SUM(net_value), 2) AS net_value
FROM sales
GROUP BY sku_code, sku_name
ORDER BY net_value DESC
LIMIT 5;

-- Q4. Monthly net value trend.
SELECT
    strftime('%Y-%m', invoice_date) AS month,
    ROUND(SUM(net_value), 2) AS net_value
FROM sales
GROUP BY month
ORDER BY month;

-- Q5. Return value as a percentage of gross sales, by region.
SELECT
    region,
    ROUND(SUM(CASE WHEN is_return = 0 THEN net_value ELSE 0 END), 2)
        AS gross_sales,
    ROUND(-SUM(CASE WHEN is_return = 1 THEN net_value ELSE 0 END), 2)
        AS return_value,
    ROUND(
        100.0 * -SUM(CASE WHEN is_return = 1 THEN net_value ELSE 0 END)
        / NULLIF(SUM(CASE WHEN is_return = 0 THEN net_value ELSE 0 END), 0),
        2
    ) AS return_percentage
FROM sales
GROUP BY region
ORDER BY return_percentage DESC;

-- Q6. Three distributors with the highest return value.
SELECT
    dist_code,
    distributor_name,
    ROUND(-SUM(net_value), 2) AS return_value
FROM sales
WHERE is_return = 1
GROUP BY dist_code, distributor_name
ORDER BY return_value DESC
LIMIT 3;
