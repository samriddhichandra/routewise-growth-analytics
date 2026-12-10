-- RouteWise Growth Analytics | PostgreSQL
-- Business question 1: Executive KPI snapshot
SELECT
    COUNT(*) AS total_orders,
    COUNT(*) FILTER (WHERE order_status = 'Completed') AS completed_orders,
    ROUND(100.0 * COUNT(*) FILTER (WHERE order_status='Completed') / COUNT(*), 2) AS completion_rate_pct,
    ROUND(SUM(gmv), 2) AS gmv,
    ROUND(SUM(platform_revenue), 2) AS platform_revenue,
    ROUND(SUM(platform_revenue - fulfillment_cost), 2) AS contribution
FROM orders;

-- Business question 2: Channel funnel and acquisition efficiency
WITH channel_funnel AS (
    SELECT acquisition_channel,
           COUNT(*) AS requests,
           COUNT(*) FILTER (WHERE order_status='Completed') AS completed,
           SUM(gmv) AS gmv,
           SUM(platform_revenue) AS revenue,
           SUM(acquisition_cost) AS spend
    FROM orders
    GROUP BY acquisition_channel
)
SELECT acquisition_channel, requests, completed,
       ROUND(100.0*completed/NULLIF(requests,0),2) AS conversion_pct,
       ROUND(gmv,2) AS gmv,
       ROUND(revenue,2) AS platform_revenue,
       ROUND(spend,2) AS acquisition_spend,
       ROUND(revenue- spend,2) AS revenue_after_acq_spend
FROM channel_funnel
ORDER BY conversion_pct DESC;

-- Business question 3: Monthly trend with month-over-month change (window function)
WITH monthly AS (
    SELECT DATE_TRUNC('month', order_timestamp)::date AS month,
           COUNT(*) AS orders,
           COUNT(*) FILTER (WHERE order_status='Completed') AS completed,
           SUM(gmv) AS gmv
    FROM orders
    GROUP BY 1
),
with_previous AS (
    SELECT *,
           LAG(gmv) OVER (ORDER BY month) AS previous_month_gmv
    FROM monthly
)
SELECT month, orders, completed,
       ROUND(100.0*completed/NULLIF(orders,0),2) AS completion_pct,
       ROUND(gmv,2) AS gmv,
       ROUND(100.0*(gmv-previous_month_gmv)/NULLIF(previous_month_gmv,0),2) AS gmv_mom_growth_pct
FROM with_previous
ORDER BY month;

-- Business question 4: Customer cohort retention (CTEs + window functions)
WITH customer_months AS (
    SELECT DISTINCT customer_id,
           DATE_TRUNC('month', order_timestamp)::date AS active_month
    FROM orders
),
first_month AS (
    SELECT customer_id, MIN(active_month) AS cohort_month
    FROM customer_months
    GROUP BY customer_id
),
cohort_activity AS (
    SELECT cm.customer_id, fm.cohort_month, cm.active_month,
           (EXTRACT(YEAR FROM AGE(cm.active_month, fm.cohort_month))*12
            + EXTRACT(MONTH FROM AGE(cm.active_month, fm.cohort_month)))::int AS month_number
    FROM customer_months cm
    JOIN first_month fm USING (customer_id)
),
cohort_size AS (
    SELECT cohort_month, COUNT(*) AS customers
    FROM first_month GROUP BY cohort_month
)
SELECT ca.cohort_month, ca.month_number,
       COUNT(DISTINCT ca.customer_id) AS active_customers,
       cs.customers AS cohort_customers,
       ROUND(100.0*COUNT(DISTINCT ca.customer_id)/cs.customers,2) AS retention_pct
FROM cohort_activity ca
JOIN cohort_size cs USING (cohort_month)
GROUP BY ca.cohort_month, ca.month_number, cs.customers
ORDER BY ca.cohort_month, ca.month_number;

-- Business question 5: City unit economics
SELECT city,
       COUNT(*) AS requests,
       COUNT(*) FILTER (WHERE order_status='Completed') AS completed,
       ROUND(100.0*COUNT(*) FILTER (WHERE order_status='Completed')/COUNT(*),2) AS completion_pct,
       ROUND(SUM(platform_revenue),2) AS platform_revenue,
       ROUND(SUM(fulfillment_cost),2) AS fulfillment_cost,
       ROUND(SUM(platform_revenue-fulfillment_cost),2) AS contribution
FROM orders
GROUP BY city
ORDER BY contribution DESC;

-- Business question 6: Rank each channel within each city
WITH city_channel AS (
    SELECT city, acquisition_channel,
           COUNT(*) AS requests,
           COUNT(*) FILTER (WHERE order_status='Completed') AS completed
    FROM orders
    GROUP BY city, acquisition_channel
)
SELECT *,
       DENSE_RANK() OVER (PARTITION BY city ORDER BY completed DESC) AS channel_rank_in_city
FROM city_channel
ORDER BY city, channel_rank_in_city;

-- Business question 7: Flag orders with unusually high discounts for QA
SELECT order_id, city, acquisition_channel, order_value, discount_amount,
       ROUND(100.0*discount_amount/NULLIF(order_value,0),2) AS discount_pct
FROM orders
WHERE discount_amount / NULLIF(order_value,0) > 0.25
ORDER BY discount_pct DESC;
