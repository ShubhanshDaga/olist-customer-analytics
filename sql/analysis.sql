-- SQLite. Aggregate items and reviews before joining to prevent fan-out.
CREATE VIEW delivered AS
WITH basket AS (
  SELECT order_id, ROUND(SUM(price),2) AS gmv FROM items GROUP BY order_id
), feedback AS (
  SELECT order_id, AVG(review_score) AS score FROM reviews GROUP BY order_id
)
SELECT o.order_id,c.customer_unique_id AS buyer,substr(order_purchase_timestamp,1,10) AS purchased,
 substr(order_purchase_timestamp,1,7) AS month, b.gmv, f.score,
 date(order_delivered_customer_date)>date(order_estimated_delivery_date) AS late,
 julianday(order_delivered_customer_date)-julianday(order_purchase_timestamp) AS transit
FROM orders o JOIN basket b USING(order_id) JOIN customers c USING(customer_id)
LEFT JOIN feedback f USING(order_id)
WHERE order_status='delivered';

-- Missing delivery timestamps remain NULL in the delay analysis.
CREATE VIEW monthly AS
WITH m AS (
 SELECT month,COUNT(*) AS orders,ROUND(SUM(gmv),2) AS gmv,
 COUNT(late) AS dated,SUM(late) AS delayed,AVG(transit) AS days
 FROM delivered GROUP BY month
)
SELECT *,gmv/LAG(gmv) OVER(ORDER BY month)-1 AS growth FROM m;

CREATE VIEW categories AS
WITH totals AS (
 SELECT COALESCE(t.product_category_name_english,p.product_category_name,'unknown') AS category,
 ROUND(SUM(i.price),2) AS gmv,COUNT(DISTINCT order_id) AS orders
 FROM items i JOIN delivered USING(order_id)
 LEFT JOIN products p USING(product_id) LEFT JOIN translation t USING(product_category_name)
 GROUP BY 1
)
SELECT *, DENSE_RANK() OVER (ORDER BY gmv DESC) AS position FROM totals;
