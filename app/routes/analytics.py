from flask import Blueprint, jsonify, request
from app.utils.db import execute_query

analytics_bp = Blueprint("analytics", __name__)

# Analytics windows are anchored to the most recent sale_date in the dataset,
# not to the server's wall-clock date. The seed data has a fixed date range;
# anchoring to CURDATE() would mean the dashboard silently shows emptier and
# emptier results as real time moves past the dataset's last loaded date.
LATEST_DATE_SUBQUERY = "(SELECT MAX(sale_date) FROM sales)"


@analytics_bp.route("/summary", methods=["GET"])
def summary():
    """Headline KPIs: total revenue, total orders, avg order value, unique customers."""
    months_back = int(request.args.get("monthsBack", 12))

    result = execute_query(
        f"""SELECT
               COUNT(*) as total_orders,
               COALESCE(SUM(revenue), 0) as total_revenue,
               COALESCE(AVG(revenue), 0) as avg_order_value,
               COUNT(DISTINCT customer_id) as unique_customers
           FROM sales
           WHERE sale_date >= DATE_SUB({LATEST_DATE_SUBQUERY}, INTERVAL %s MONTH)""",
        (months_back,)
    )
    return jsonify(result[0])


@analytics_bp.route("/revenue-trend", methods=["GET"])
def revenue_trend():
    """Monthly revenue trend - aggregated in MySQL, not pulled row-by-row into Python."""
    months_back = int(request.args.get("monthsBack", 12))

    result = execute_query(
        f"""SELECT
               DATE_FORMAT(sale_date, '%%Y-%%m') as month,
               SUM(revenue) as revenue,
               COUNT(*) as order_count
           FROM sales
           WHERE sale_date >= DATE_SUB({LATEST_DATE_SUBQUERY}, INTERVAL %s MONTH)
           GROUP BY DATE_FORMAT(sale_date, '%%Y-%%m')
           ORDER BY month ASC""",
        (months_back,)
    )
    return jsonify(result)


@analytics_bp.route("/revenue-by-category", methods=["GET"])
def revenue_by_category():
    months_back = int(request.args.get("monthsBack", 12))

    result = execute_query(
        f"""SELECT
               p.category,
               SUM(s.revenue) as revenue,
               COUNT(*) as order_count
           FROM sales s
           JOIN products p ON s.product_id = p.product_id
           WHERE s.sale_date >= DATE_SUB({LATEST_DATE_SUBQUERY}, INTERVAL %s MONTH)
           GROUP BY p.category
           ORDER BY revenue DESC""",
        (months_back,)
    )
    return jsonify(result)


@analytics_bp.route("/revenue-by-region", methods=["GET"])
def revenue_by_region():
    months_back = int(request.args.get("monthsBack", 12))

    result = execute_query(
        f"""SELECT
               c.region,
               SUM(s.revenue) as revenue,
               COUNT(*) as order_count
           FROM sales s
           JOIN customers c ON s.customer_id = c.customer_id
           WHERE s.sale_date >= DATE_SUB({LATEST_DATE_SUBQUERY}, INTERVAL %s MONTH)
           GROUP BY c.region
           ORDER BY revenue DESC""",
        (months_back,)
    )
    return jsonify(result)


@analytics_bp.route("/top-products", methods=["GET"])
def top_products():
    limit = min(int(request.args.get("limit", 10)), 50)
    months_back = int(request.args.get("monthsBack", 12))

    result = execute_query(
        f"""SELECT
               p.product_id, p.product_name, p.category,
               SUM(s.revenue) as revenue,
               SUM(s.quantity) as units_sold
           FROM sales s
           JOIN products p ON s.product_id = p.product_id
           WHERE s.sale_date >= DATE_SUB({LATEST_DATE_SUBQUERY}, INTERVAL %s MONTH)
           GROUP BY p.product_id, p.product_name, p.category
           ORDER BY revenue DESC
           LIMIT %s""",
        (months_back, limit)
    )
    return jsonify(result)


@analytics_bp.route("/customer-segments", methods=["GET"])
def customer_segments():
    months_back = int(request.args.get("monthsBack", 12))

    result = execute_query(
        f"""SELECT
               c.segment,
               SUM(s.revenue) as revenue,
               COUNT(DISTINCT c.customer_id) as customer_count,
               COUNT(*) as order_count
           FROM sales s
           JOIN customers c ON s.customer_id = c.customer_id
           WHERE s.sale_date >= DATE_SUB({LATEST_DATE_SUBQUERY}, INTERVAL %s MONTH)
           GROUP BY c.segment
           ORDER BY revenue DESC""",
        (months_back,)
    )
    return jsonify(result)
