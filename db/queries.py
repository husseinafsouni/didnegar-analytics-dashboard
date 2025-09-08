"""
queries.py

A collection of parameterized SQL query functions for retrieving and analyzing
WooCommerce and WordPress e-commerce data via an active SQLAlchemy engine.

Each function encapsulates a specific business intelligence or reporting use case,
returning results as pandas DataFrames. Provided queries cover a wide range of
analytics, including:

- Sales performance (monthly revenue, AOV, top products, category performance)
- Customer behavior (repeat purchase rate, CLV, segmentation, high-value customers)
- Marketing metrics (coupon usage, loyalty program engagement, form conversions)
- Inventory insights (stock levels, turnover rates, attribute popularity)
- Historical and trend analyses (yearly breakdowns, monthly trends, recent purchases)

Intended for integration into analytics dashboards, data pipelines, or reporting
scripts where consistent, reusable database access patterns are required.
"""

__all__ = [
    "get_monthly_sales",
    "get_average_order_value",
    "get_top_selling_products",
    "get_coupon_effectiveness",
    "get_repeat_purchase_rate",
    "get_customer_clv",
    "get_available_years",
    "get_product_attributes_popularity",
    "get_product_list",
    "get_top_categories_by_month",
    "get_category_performance",
    "get_attribute_popularity",
    "get_stock_levels",
    "get_coupon_redemption_trend",
    "get_top_coupons",
    "get_loyalty_engagement_trend",
    "get_top_loyalty_users",
    "get_recent_purchases",
    "get_product_purchase_details",
    "get_customer_segments",
    "get_stock_turnover",
    "get_form_submission_years",
    "get_form_to_purchase_conversion",
    "get_form_submissions_trend",
    "get_loyalty_engagement",
    "get_product_attributes",
    "get_high_value_customers",
    "get_customer_segment_counts",
    "get_customer_purchase_history",
    "get_all_purchases",
]

from sqlalchemy import text
import pandas as pd

# Each function receives an active SQLAlchemy engine object


def get_monthly_sales(engine, year):
    """
    Retrieve monthly sales data for completed orders in a given year.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance
        year (int): Year to filter sales data

    Returns:
        pd.DataFrame: Contains columns:
            - month: Formatted as 'YYYY-MM'
            - net_total: Total net sales for the month
    """
    query = text(
        """
        SELECT DATE_FORMAT(date_created, '%Y-%m') AS month, 
               SUM(net_total) AS net_total
        FROM orders
        WHERE status = 'wc-completed' AND YEAR(date_created) = :year
        GROUP BY month
        ORDER BY month;
    """
    )
    return pd.read_sql(query, engine, params={"year": year})


def get_average_order_value(engine, year):
    """
    Calculate average order value (AOV) for completed orders in a given year.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance
        year (int): Year to filter orders

    Returns:
        pd.DataFrame: Contains single column:
            - aov: Average order value
    """
    query = text(
        """
        SELECT 
            ROUND(SUM(net_total) / COUNT(order_id)) AS aov
        FROM orders
        WHERE status = 'wc-completed' AND YEAR(date_created) = :year;
    """
    )
    return pd.read_sql(query, engine, params={"year": year})


def get_top_selling_products(engine, year, limit=10):
    """
    Retrieve top selling products by quantity sold in a given year.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance
        year (int): Year to filter product sales
        limit (int): Number of top products to return (default: 10)

    Returns:
        pd.DataFrame: Contains columns:
            - product_name: Name of product
            - total_quantity: Total quantity sold
            - net_revenue: Total net revenue generated
    """
    query = text(
        """
        SELECT 
            COALESCE(parent.post_title, p.post_title) AS product_name,
            SUM(wp.product_qty) AS total_quantity,
            SUM(wp.product_net_revenue) AS net_revenue
        FROM order_items wp
        JOIN products p ON wp.product_id = p.ID
        LEFT JOIN products parent ON p.post_parent = parent.ID
        JOIN orders os ON wp.order_id = os.order_id
        WHERE YEAR(wp.date_created) = :year
            AND os.status = 'wc-completed'
            AND p.post_type IN ('product', 'product_variation')
        GROUP BY COALESCE(parent.post_title, p.post_title)
        ORDER BY total_quantity DESC
        LIMIT :limit;
    """
    )
    return pd.read_sql(query, engine, params={"year": year, "limit": limit})


def get_coupon_effectiveness(engine, year):
    """
    Calculate coupon usage statistics for a given year.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance
        year (int): Year to filter coupon data

    Returns:
        pd.DataFrame: Contains columns:
            - coupon_orders: Number of orders using coupons
            - total_discount: Total discount amount applied
    """
    query = text(
        """
        SELECT 
            COUNT(DISTINCT cl.order_id) AS coupon_orders,
            SUM(cl.discount_amount) AS total_discount
        FROM order_coupons cl
        JOIN orders os ON cl.order_id = os.order_id
        WHERE YEAR(cl.date_created) = :year
            AND os.status = 'wc-completed';
    """
    )
    return pd.read_sql(query, engine, params={"year": year})


def get_repeat_purchase_rate(engine, year):
    """
    Calculate repeat purchase rate for customers in a given year.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance
        year (int): Year to analyze customer behavior

    Returns:
        pd.DataFrame: Contains columns:
            - repeat_customers: Number of returning customers
            - total_orders: Total orders placed
            - repeat_rate: Percentage of repeat purchases
    """
    query = text(
        """
        SELECT 
            SUM(CASE WHEN returning_customer = 1 THEN 1 ELSE 0 END) AS repeat_customers,
            COUNT(order_id) AS total_orders,
            ROUND(100.0 * SUM(CASE WHEN returning_customer = 1 THEN 1 ELSE 0 END) / COUNT(order_id), 2) AS repeat_rate
        FROM orders
        WHERE status = 'wc-completed' AND YEAR(date_created) = :year;
    """
    )
    return pd.read_sql(query, engine, params={"year": year})


def get_customer_clv(engine):
    """
    Calculate customer lifetime value (CLV) metrics.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance

    Returns:
        pd.DataFrame: Contains columns:
            - first_name_generic: Customer first name
            - last_name_generic: Customer last name
            - total_orders: Total orders placed
            - lifetime_value: Total revenue generated
            - last_purchase: Date of last purchase
    """
    query = text(
        """
        SELECT 
            cl.first_name_generic,
            cl.last_name_generic,
            COUNT(os.order_id) AS total_orders,
            SUM(os.net_total) AS lifetime_value,
            MAX(os.date_created) AS last_purchase
        FROM orders os
        JOIN customers cl ON os.customer_id = cl.customer_id
        WHERE os.status = 'wc-completed'
        GROUP BY os.customer_id, cl.first_name_generic, cl.last_name_generic
        ORDER BY lifetime_value DESC;
    """
    )
    return pd.read_sql(query, engine)


def get_available_years(engine):
    """
    Retrieve distinct years with completed orders.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance

    Returns:
        pd.DataFrame: Contains column:
            - year: Distinct years with completed orders
    """
    query = """
        SELECT DISTINCT YEAR(date_created) AS year 
        FROM orders 
        WHERE status = 'wc-completed'
        ORDER BY year DESC;
    """
    return pd.read_sql(query, engine)


def get_product_attributes_popularity(engine):
    """
    Retrieve popular product attributes based on usage count.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance

    Returns:
        pd.DataFrame: Contains columns:
            - attribute: Product attribute name
            - product_count: Number of products with this attribute
    """
    query = text(
        """
        SELECT t.name AS attribute, 
               COUNT(*) AS product_count
        FROM product_attributes a
        JOIN terms t ON a.term_id = t.term_id
        JOIN products p ON a.product_id = p.ID
        WHERE p.post_type = 'product'
            AND t.name NOT IN ('دارد', 'ندارد', '-', 'متفرقه')
        GROUP BY t.name
        ORDER BY product_count DESC
        LIMIT 10;
    """
    )
    return pd.read_sql(query, engine)


def get_product_list(engine):
    """
    Retrieve list of published products.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance

    Returns:
        pd.DataFrame: Contains column:
            - name: Product names
    """
    query = text(
        """
        SELECT DISTINCT post_title AS name
        FROM products
        WHERE post_type = 'product' AND post_status = 'publish'
        ORDER BY post_title;
    """
    )
    return pd.read_sql(query, engine)


def get_top_categories_by_month(engine, year):
    """
    Retrieve top product categories by order count per month.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance
        year (int): Year to analyze category performance

    Returns:
        pd.DataFrame: Contains columns:
            - month: Formatted as 'YYYY-MM'
            - category: Product category name
            - order_count: Number of orders in category
    """
    query = text(
        """
        SELECT DATE_FORMAT(o.date_created, '%Y-%m') AS month,
               t.name AS category,
               COUNT(DISTINCT o.order_id) AS order_count
        FROM order_items o
        JOIN orders os ON o.order_id = os.order_id
        JOIN term_relationships tr ON o.product_id = tr.object_id
        JOIN term_taxonomy tt ON tr.term_taxonomy_id = tt.term_taxonomy_id
        JOIN terms t ON tt.term_id = t.term_id
        WHERE tt.taxonomy = 'product_cat' 
            AND YEAR(o.date_created) = :year
            AND os.status = 'wc-completed'
        GROUP BY month, category
        ORDER BY month, order_count DESC;
    """
    )
    return pd.read_sql(query, engine, params={"year": year})


def get_category_performance(engine, year):
    """
    Calculate performance metrics for product categories in a given year.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance
        year (int): Year to analyze category performance

    Returns:
        pd.DataFrame: Contains columns:
            - category_name: Product category name
            - orders_in_category: Number of orders in category
            - revenue_in_category: Total revenue from category
            - avg_order_value: Average order value for category
    """
    query = text("""
    WITH order_products AS (
        SELECT
            op.order_id,
            op.product_id,
            op.product_net_revenue
        FROM order_items op
        JOIN orders os 
            ON op.order_id = os.order_id
        WHERE os.status = 'wc-completed'
            AND YEAR(os.date_created) = :year
    ),
    product_categories AS (
        SELECT
            tr.object_id AS product_id,
            t.name AS category_name
        FROM term_relationships tr
        JOIN term_taxonomy tt 
            ON tr.term_taxonomy_id = tt.term_taxonomy_id
        JOIN terms t 
            ON tt.term_id = t.term_id
        WHERE tt.taxonomy = 'product_cat'
    )
    SELECT
        pc.category_name,
        COUNT(DISTINCT op.order_id) AS orders_in_category,
        SUM(op.product_net_revenue) AS revenue_in_category,
        ROUND(
            SUM(op.product_net_revenue) / COUNT(DISTINCT op.order_id), 2
        ) AS avg_order_value
    FROM order_products op
    JOIN product_categories pc 
        ON op.product_id = pc.product_id
    GROUP BY pc.category_name
    ORDER BY revenue_in_category DESC;
    """)
    return pd.read_sql(query, engine, params={"year": year})


def get_attribute_popularity(engine):
    """
    Retrieve popularity metrics for product attributes.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance

    Returns:
        pd.DataFrame: Contains columns:
            - attribute_name: Product attribute name
            - product_count: Products with attribute
            - order_count: Orders containing attribute
            - units_sold: Units sold with attribute
    """
    query = text(
        """
        SELECT 
            t.name AS attribute_name,
            COUNT(DISTINCT a.product_id) AS product_count,
            COUNT(DISTINCT op.order_id) AS order_count,
            SUM(op.product_qty) AS units_sold
        FROM product_attributes a
        JOIN terms t ON a.term_id = t.term_id
        LEFT JOIN order_items op ON a.product_id = op.product_id
        LEFT JOIN orders os ON op.order_id = os.order_id
            AND os.status = 'wc-completed'
        WHERE t.name NOT IN ('دارد', 'ندارد', '-', 'متفرقه')
        GROUP BY t.name
        ORDER BY units_sold DESC
        LIMIT 10;
    """
    )
    return pd.read_sql(query, engine)


def get_stock_levels(engine):
    """
    Retrieve current stock levels summary.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance

    Returns:
        pd.DataFrame: Contains columns:
            - stock_status: Stock status (instock, outofstock, etc.)
            - product_count: Products in this status
            - total_quantity: Total stock quantity
    """
    query = text(
        """
        SELECT 
            pml.stock_status,
            COUNT(*) AS product_count,
            SUM(pml.stock_quantity) AS total_quantity
        FROM product_meta pml
        GROUP BY pml.stock_status;
    """
    )
    return pd.read_sql(query, engine)


def get_coupon_redemption_trend(engine, year):
    """
    Retrieve monthly coupon redemption trends.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance
        year (int): Year to analyze coupon usage

    Returns:
        pd.DataFrame: Contains columns:
            - month: Formatted as 'YYYY-MM'
            - coupon_orders: Orders using coupons
            - total_discount: Total discount applied
    """
    query = text(
        """
        SELECT 
            DATE_FORMAT(cl.date_created, '%Y-%m') AS month,
            COUNT(DISTINCT cl.order_id) AS coupon_orders,
            SUM(cl.discount_amount) AS total_discount
        FROM order_coupons cl
        JOIN orders os ON cl.order_id = os.order_id
        WHERE YEAR(cl.date_created) = :year
            AND os.status = 'wc-completed'
        GROUP BY month
        ORDER BY month;
    """
    )
    return pd.read_sql(query, engine, params={"year": year})


def get_top_coupons(engine, year, limit=10):
    """
    Retrieve top performing coupons by usage.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance
        year (int): Year to analyze coupon performance
        limit (int): Number of top coupons to return (default: 10)

    Returns:
        pd.DataFrame: Contains columns:
            - coupon_name: Coupon name/code
            - usage_count: Number of times used
            - total_discount: Total discount applied
    """
    query = text(
        """
        SELECT 
            c.post_title AS coupon_name,
            COUNT(DISTINCT cl.order_id) AS usage_count,
            SUM(cl.discount_amount) AS total_discount
        FROM order_coupons cl
        JOIN orders os ON cl.order_id = os.order_id
        JOIN products c ON cl.coupon_id = c.ID
        WHERE YEAR(cl.date_created) = :year
            AND os.status = 'wc-completed'
            AND c.post_type = 'shop_coupon'
        GROUP BY coupon_name
        ORDER BY usage_count DESC
        LIMIT :limit;
    """
    )
    return pd.read_sql(query, engine, params={"year": year, "limit": limit})


def get_loyalty_engagement_trend(engine, year):
    """
    Retrieve monthly loyalty program engagement metrics.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance
        year (int): Year to analyze loyalty program

    Returns:
        pd.DataFrame: Contains columns:
            - month: Formatted as 'YYYY-MM'
            - points_earned: Points earned by customers
            - points_redeemed: Points redeemed by customers
    """
    query = text(
        """
        SELECT 
            DATE_FORMAT(date, '%Y-%m') AS month,
            SUM(CASE WHEN points > 0 THEN points ELSE 0 END) AS points_earned,
            SUM(CASE WHEN points < 0 THEN ABS(points) ELSE 0 END) AS points_redeemed
        FROM loyalty_points
        WHERE YEAR(date) = :year
        GROUP BY month
        ORDER BY month;
    """
    )
    return pd.read_sql(query, engine, params={"year": year})


def get_top_loyalty_users(engine, year, limit=10):
    """
    Retrieve top users by loyalty points earned.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance
        year (int): Year to analyze loyalty points
        limit (int): Number of top users to return (default: 10)

    Returns:
        pd.DataFrame: Contains columns:
            - user_name: User display name
            - points_earned: Total points earned
    """
    query = text(
        """
        SELECT 
            u.display_name AS user_name,
            SUM(CASE WHEN p.points > 0 THEN p.points ELSE 0 END) AS points_earned
        FROM loyalty_points p
        JOIN users u ON p.user_id = u.ID
        WHERE YEAR(p.date) = :year
        GROUP BY p.user_id, u.display_name
        ORDER BY points_earned DESC
        LIMIT :limit;
    """
    )
    return pd.read_sql(query, engine, params={"year": year, "limit": limit})


def get_recent_purchases(engine, limit=10):
    """
    Retrieve most recent completed purchases.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance
        limit (int): Number of recent purchases to return (default: 10)

    Returns:
        pd.DataFrame: Contains columns:
            - order_id: Order ID
            - purchase_date: Date of purchase
            - customer_name: Customer full name
            - email_generic: Customer email_generic
            - phone_generic: Customer phone_generic number
            - products: Comma-separated list of products
            - total_amount: Total order amount
    """
    query = text(
        """
        SELECT 
            os.order_id,
            os.date_created AS purchase_date,
            CONCAT(cl.first_name_generic, ' ', cl.last_name_generic) AS customer_name,
            cl.email_generic,
            COALESCE(um.meta_value, 'N/A') AS phone_generic,
            GROUP_CONCAT(p.post_title SEPARATOR ', ') AS products,
            os.net_total AS total_amount
        FROM orders os
        JOIN customers cl ON os.customer_id = cl.customer_id
        JOIN order_items op ON os.order_id = op.order_id
        JOIN products p ON op.product_id = p.ID
        LEFT JOIN user_meta um ON cl.user_id = um.user_id 
            AND um.meta_key = 'mobile_user'
        WHERE os.status = 'wc-completed'
        GROUP BY os.order_id, os.date_created, cl.first_name_generic, cl.last_name_generic, cl.email_generic, um.meta_value, os.net_total
        ORDER BY os.date_created DESC
        LIMIT :limit;
    """
    )
    return pd.read_sql(query, engine, params={"limit": limit})


def get_product_purchase_details(engine, product_name, year):
    """
    Retrieve purchase details for a specific product in a given year.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance
        product_name (str): Name of product to search for
        year (int): Year to filter purchases

    Returns:
        pd.DataFrame: Contains columns:
            - purchase_date: Date of purchase
            - customer_name: Customer full name
            - customer_email_generic: Customer email_generic
            - phone_generic: Customer phone_generic number
            - purchased_products: All products in the order
            - searched_product_qty: Quantity of searched product in order
    """
    query = text(
        """
        SELECT 
            os.date_created AS purchase_date,
            CONCAT(cl.first_name_generic, ' ', cl.last_name_generic) AS customer_name,
            cl.email_generic AS customer_email_generic,
            COALESCE(um.meta_value, 'N/A') AS phone_generic,
            GROUP_CONCAT(DISTINCT p.post_title SEPARATOR ', ') AS purchased_products,
            SUM(CASE WHEN p.post_title = :product_name THEN op.product_qty ELSE 0 END) AS searched_product_qty
        FROM order_items op
        JOIN orders os ON op.order_id = os.order_id
        JOIN products p ON op.product_id = p.ID
        JOIN customers cl ON os.customer_id = cl.customer_id
        LEFT JOIN user_meta um ON cl.user_id = um.user_id 
            AND um.meta_key = 'mobile_user'
        WHERE YEAR(os.date_created) = :year
            AND os.status = 'wc-completed'
            AND op.order_id IN (
                SELECT op_inner.order_id
                FROM order_items op_inner
                JOIN products p_inner ON op_inner.product_id = p_inner.ID
                WHERE p_inner.post_title = :product_name
            )
        GROUP BY os.order_id, os.date_created, cl.first_name_generic, cl.last_name_generic, cl.email_generic, um.meta_value
        ORDER BY os.date_created DESC;
    """
    )
    return pd.read_sql(
        query, engine, params={"product_name": product_name, "year": year}
    )


def get_customer_segments(engine):
    """
    Categorize customers into segments based on purchase behavior.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance

    Returns:
        pd.DataFrame: Contains columns:
            - customer_id: Unique customer ID
            - customer_name: Customer full name
            - email_generic: Customer email_generic
            - phone_generic: Customer phone_generic number
            - order_count: Total orders placed
            - total_spent: Total amount spent
            - purchased_categories: Product categories purchased
            - behavior_segment: Behavioral segmentation
            - product_segment: Product preference segmentation
    """
    query = text(
        """
        WITH customer_stats AS (
            SELECT 
                cl.customer_id,
                CONCAT(cl.first_name_generic, ' ', cl.last_name_generic) AS customer_name,
                cl.email_generic,  -- Add email_generic
                cl.user_id,  -- Add user_id to join for phone_generic
                COUNT(DISTINCT os.order_id) AS order_count,
                SUM(os.net_total) AS total_spent,
                MAX(os.date_created) AS last_purchase_date,
                DATEDIFF(NOW(), MAX(os.date_created)) AS days_since_last_purchase
            FROM customers cl
            JOIN orders os ON cl.customer_id = os.customer_id
            WHERE os.status = 'wc-completed'
            GROUP BY cl.customer_id, cl.first_name_generic, cl.last_name_generic, cl.email_generic, cl.user_id
        ),
        category_purchases AS (
            SELECT 
                os.customer_id,
                GROUP_CONCAT(DISTINCT t.name SEPARATOR ', ') AS purchased_categories
            FROM orders os
            JOIN order_items op ON os.order_id = op.order_id
            JOIN term_relationships tr ON op.product_id = tr.object_id
            JOIN term_taxonomy tt ON tr.term_taxonomy_id = tt.term_taxonomy_id
            JOIN terms t ON tt.term_id = t.term_id
            WHERE tt.taxonomy = 'product_cat'
            GROUP BY os.customer_id
        )
        SELECT 
            cs.customer_id,
            cs.customer_name,
            cs.email_generic,  -- Include email_generic
            COALESCE(um.meta_value, 'N/A') AS phone_generic,  -- Get phone_generic
            cs.order_count,
            cs.total_spent,
            cp.purchased_categories,
            CASE
                WHEN cs.order_count >= 3 AND cs.total_spent >= 10000000 THEN 'مشتریان دائمی پرسود'
                WHEN cs.order_count <= 2 AND cs.total_spent >= 5000000 THEN 'مشتریان پرسود با تعداد تکرار خرید پایین'
                WHEN cs.order_count = 1 THEN 'مشتریان با تعداد خرید یک بار'
                ELSE 'غیره'
            END AS behavior_segment,
            CASE
                WHEN cp.purchased_categories LIKE '%حرفه‌ای%' OR cp.purchased_categories LIKE '%Pro%' THEN 'مشتریان تجهیزات حرفه‌ای'
                WHEN cs.total_spent / cs.order_count <= 1000000 THEN 'خریداران سطح مبتدی / بودجه محدود'
                WHEN cp.purchased_categories LIKE '%آموزش%' OR cp.purchased_categories LIKE '%Education%' THEN 'خریداران محصولات آموزشی'
                ELSE 'خریداران عمومی'
            END AS product_segment
        FROM customer_stats cs
        LEFT JOIN category_purchases cp ON cs.customer_id = cp.customer_id
        LEFT JOIN user_meta um ON cs.user_id = um.user_id 
            AND um.meta_key = 'mobile_user'  -- Join for phone_generic number
    """
    )
    return pd.read_sql(query, engine)


def get_stock_turnover(engine):
    """
    Calculate stock turnover rates for products.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance

    Returns:
        pd.DataFrame: Contains columns:
            - product_name: Product name
            - total_sold: Units sold
            - current_stock: Current stock quantity
            - turnover_rate: Stock turnover ratio
    """
    query = text(
        """
    WITH sales AS (
      SELECT
        op.product_id,
        SUM(op.product_qty) AS total_sold
      FROM order_items op
      JOIN orders os
        ON op.order_id = os.order_id
      WHERE os.status = 'wc-completed'
      GROUP BY op.product_id
    ),
    stock AS (
      SELECT
        product_id,
        stock_quantity AS current_stock
      FROM product_meta
      WHERE meta_key = 'stock_quantity'
    ),
    joined AS (
      SELECT
        s.product_id,
        s.total_sold,
        st.current_stock
      FROM sales s
      LEFT JOIN stock st
        ON s.product_id = st.product_id
    )
    SELECT
      p.post_title                 AS product_name,
      j.total_sold,
      j.current_stock,
      ROUND(j.total_sold / NULLIF(j.current_stock, 0), 2) AS turnover_rate
    FROM joined j
    JOIN products p
      ON j.product_id = p.ID
    WHERE p.post_type = 'product'
    ORDER BY turnover_rate DESC;
    """
    )
    return pd.read_sql(query, engine)


def get_form_submission_years(engine):
    """
    Retrieve distinct years with form submissions.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance

    Returns:
        pd.DataFrame: Contains column:
            - year: Distinct years with form submissions
    """
    query = text(
        """
        SELECT DISTINCT YEAR(date_created) AS year 
        FROM form_entries
        ORDER BY year DESC;
    """
    )
    return pd.read_sql(query, engine)


def get_form_to_purchase_conversion(engine):
    """
    Calculate form-to-purchase conversion rate.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance

    Returns:
        pd.DataFrame: Contains columns:
            - form_submitters: Number of form submitters
            - purchasers: Number who made purchases
            - conversion_pct: Conversion percentage
    """
    query = text(
        """
    SELECT
      COUNT(DISTINCT e.created_by)                               AS form_submitters,
      COUNT(DISTINCT os.customer_id)                             AS purchasers,
      ROUND(
        100.0 * COUNT(DISTINCT os.customer_id)
              / NULLIF(COUNT(DISTINCT e.created_by), 0),
        2
      )                                                         AS conversion_pct
    FROM form_entries e
    LEFT JOIN customers cl
      ON e.created_by = cl.user_id
    LEFT JOIN orders os
      ON cl.customer_id = os.customer_id
      AND os.status = 'wc-completed';
    """
    )
    return pd.read_sql(query, engine)


def get_form_submissions_trend(engine):
    """
    Retrieve monthly form submission trends.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance

    Returns:
        pd.DataFrame: Contains columns:
            - month: Formatted as 'YYYY-MM'
            - submissions: Number of form submissions
    """
    query = text(
        """
        SELECT DATE_FORMAT(date_created, '%Y-%m') AS month, 
               COUNT(id) AS submissions
        FROM form_entries
        GROUP BY month
        ORDER BY month;
    """
    )
    return pd.read_sql(query, engine)


def get_loyalty_engagement(engine):
    """
    Retrieve monthly loyalty program engagement metrics.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance

    Returns:
        pd.DataFrame: Contains columns:
            - month: Formatted as 'YYYY-MM'
            - event_count: Number of loyalty events
            - total_points: Total points awarded/redeemed
    """
    query = text(
        """
        SELECT DATE_FORMAT(date, '%Y-%m') AS month,
               COUNT(id) AS event_count,
               SUM(points) AS total_points
        FROM loyalty_points
        GROUP BY month
        ORDER BY month;
    """
    )
    return pd.read_sql(query, engine)


def get_product_attributes(engine):
    """
    Retrieve product attribute usage statistics.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance

    Returns:
        pd.DataFrame: Contains columns:
            - attribute_name: Product attribute name
            - usage_count: Number of products using attribute
    """
    query = text(
        """
        SELECT t.name AS attribute_name, 
               COUNT(*) AS usage_count
        FROM product_attributes a
        JOIN terms t ON a.term_id = t.term_id
        GROUP BY t.name
        ORDER BY usage_count DESC;
    """
    )
    return pd.read_sql(query, engine)


def get_high_value_customers(engine, clv_threshold=10000000, recent_months=6, limit=50):
    """
    Identify high-value customers based on lifetime value.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance
        clv_threshold (int): Minimum lifetime value to consider (default: 10,000,000)
        recent_months (int): Lookback period for recent spend (default: 6 months)
        limit (int): Maximum number of customers to return (default: 50)

    Returns:
        pd.DataFrame: Contains columns:
            - customer_id: Unique customer ID
            - customer_name: Customer full name
            - email_generic: Customer email_generic
            - phone_generic: Customer phone_generic number
            - country_generic: Customer country_generic
            - city_generic: Customer city_generic
            - total_orders: Total orders placed
            - lifetime_value: Total revenue generated
            - last_purchase_date: Date of last purchase
            - recent_products: Recently purchased products
            - recent_spend: Total spend in recent period
    """
    query = text(
        """
        WITH stats AS (
          SELECT
            customer_id,
            COUNT(order_id)                             AS total_orders,
            SUM(net_total)                              AS lifetime_value,
            MAX(date_created)                           AS last_purchase_date,
            SUM(CASE
                  WHEN date_created >= DATE_SUB(NOW(), INTERVAL :recent_months MONTH)
                  THEN net_total ELSE 0
                END)                                     AS recent_spend
          FROM orders
          WHERE status = 'wc-completed'
          GROUP BY customer_id
        )

        SELECT
          cl.customer_id,
          CONCAT(cl.first_name_generic, ' ', cl.last_name_generic)     AS customer_name,
          cl.email_generic,
          COALESCE(um.meta_value, 'N/A')                AS phone_generic,
          cl.country_generic,
          cl.city_generic,
          s.total_orders,
          s.lifetime_value,
          s.last_purchase_date,
          rp.recent_products,
          s.recent_spend
        FROM customers cl
        JOIN stats s  ON cl.customer_id = s.customer_id
        LEFT JOIN user_meta um
          ON cl.user_id = um.user_id
          AND um.meta_key = 'mobile_user'
        LEFT JOIN (
          SELECT
            os.customer_id,
            GROUP_CONCAT(DISTINCT p.post_title ORDER BY os.date_created DESC SEPARATOR ', ')
              AS recent_products
          FROM orders os
          JOIN order_items op
            ON os.order_id = op.order_id
          JOIN products p
            ON op.product_id = p.ID
          WHERE os.status = 'wc-completed'
            AND os.date_created >= DATE_SUB(NOW(), INTERVAL :recent_months MONTH)
          GROUP BY os.customer_id
        ) rp
          ON cl.customer_id = rp.customer_id
        WHERE s.lifetime_value >= :clv_threshold
        ORDER BY s.lifetime_value DESC
        LIMIT :limit;
    """
    )
    return pd.read_sql(
        query,
        engine,
        params={
            "clv_threshold": clv_threshold,
            "recent_months": recent_months,
            "limit": limit,
        },
    )


def get_customer_segment_counts(engine):
    """
    Calculate customer segmentation counts by behavior and product preference.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance

    Returns:
        pd.DataFrame: Contains columns:
            - segment_type: 'Behavior' or 'Product'
            - segment_name: Name of segment category
            - customer_count: Number of customers in segment
    """
    query = text(
        """
    WITH customer_stats AS (
      SELECT
        cl.customer_id,
        CONCAT(cl.first_name_generic,' ',cl.last_name_generic) AS customer_name,
        COUNT(DISTINCT os.order_id)            AS order_count,
        SUM(os.net_total)                      AS total_spent
      FROM customers cl
      JOIN orders os
        ON cl.customer_id = os.customer_id
      WHERE os.status = 'wc-completed'
      GROUP BY cl.customer_id, cl.first_name_generic, cl.last_name_generic
    ),
    category_purchases AS (
      SELECT
        os.customer_id,
        GROUP_CONCAT(DISTINCT t.name SEPARATOR ', ') AS purchased_categories
      FROM orders os
      JOIN order_items op
        ON os.order_id = op.order_id
      JOIN term_relationships tr
        ON op.product_id = tr.object_id
      JOIN term_taxonomy tt
        ON tr.term_taxonomy_id = tt.term_taxonomy_id
      JOIN terms t
        ON tt.term_id = t.term_id
      WHERE tt.taxonomy = 'product_cat'
        AND os.status = 'wc-completed'
      GROUP BY os.customer_id
    ),
    segments AS (
      SELECT
        cs.customer_id,
        CASE
          WHEN cs.order_count >= 3 AND cs.total_spent >= 10000000 THEN 'مشتریان دائمی پرسود'
          WHEN cs.order_count <= 2 AND cs.total_spent >= 5000000  THEN 'مشتریان پرسود با تعداد تکرار خرید پایین'
          WHEN cs.order_count = 1                              THEN 'مشتریان با تعداد خرید یک بار'
          ELSE 'غیره'
        END AS behavior_segment,
        CASE
          WHEN cp.purchased_categories LIKE '%حرفه‌ای%'
            OR LOWER(cp.purchased_categories) LIKE '%pro%'   THEN 'مشتریان تجهیزات حرفه‌ای'
          WHEN cs.total_spent / cs.order_count <= 1000000    THEN 'خریداران سطح مبتدی / بودجه محدود'
          WHEN cp.purchased_categories LIKE '%آموزش%'
            OR LOWER(cp.purchased_categories) LIKE '%education%' THEN 'خریداران محصولات آموزشی'
          ELSE 'خریداران عمومی'
        END AS product_segment
      FROM customer_stats cs
      LEFT JOIN category_purchases cp
        ON cs.customer_id = cp.customer_id
    )
    SELECT 'Behavior' AS segment_type, behavior_segment AS segment_name, COUNT(*) AS customer_count
    FROM segments
    GROUP BY behavior_segment

    UNION ALL

    SELECT 'Product' AS segment_type, product_segment AS segment_name, COUNT(*) AS customer_count
    FROM segments
    GROUP BY product_segment;
    """
    )
    return pd.read_sql(query, engine)


def get_customer_purchase_history(engine, customer_id):
    """
    Retrieve purchase history for a specific customer.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance
        customer_id (int): ID of customer to query

    Returns:
        pd.DataFrame: Contains columns:
            - product_name: Name of purchased product
            - date_created: Date of purchase
            - product_qty: Quantity purchased
    """
    query = text(
        """
        SELECT p.post_title AS product_name, op.date_created, op.product_qty
        FROM order_items op
        JOIN products p ON op.product_id = p.ID
        JOIN orders os ON op.order_id = os.order_id
        WHERE os.customer_id = :customer_id
        ORDER BY op.date_created DESC
    """
    )
    return pd.read_sql(query, engine, params={"customer_id": customer_id})


def get_all_purchases(engine):
    """
    Retrieve all completed purchases across all customers.

    Parameters:
        engine (sqlalchemy.engine.Engine): Database engine instance

    Returns:
        pd.DataFrame: Contains columns:
            - customer_id: Unique customer ID
            - product_id: Product ID
            - product_name: Name of purchased product
    """
    query = text(
        """
        SELECT os.customer_id, op.product_id, p.post_title AS product_name
        FROM order_items op
        JOIN products p ON op.product_id = p.ID
        JOIN orders os ON op.order_id = os.order_id
        WHERE os.status = 'wc-completed'
    """
    )
    return pd.read_sql(query, engine)
