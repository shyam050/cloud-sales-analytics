from flask import Blueprint, jsonify, request
from app.utils.db import execute_query

sales_bp = Blueprint("sales", __name__)

JOINED_SELECT = """
    SELECT s.sale_id, s.sale_date, s.quantity, s.discount_pct, s.revenue,
           p.product_id, p.product_name, p.category,
           c.customer_id, c.customer_name, c.region, c.segment
    FROM sales s
    JOIN products p ON s.product_id = p.product_id
    JOIN customers c ON s.customer_id = c.customer_id
"""


@sales_bp.route("", methods=["GET"])
def list_sales():
    page = int(request.args.get("page", 1))
    size = min(int(request.args.get("size", 20)), 100)
    offset = (page - 1) * size

    region = request.args.get("region")
    category = request.args.get("category")
    start_date = request.args.get("startDate")
    end_date = request.args.get("endDate")

    conditions = []
    params = []
    if region:
        conditions.append("c.region = %s")
        params.append(region)
    if category:
        conditions.append("p.category = %s")
        params.append(category)
    if start_date:
        conditions.append("s.sale_date >= %s")
        params.append(start_date)
    if end_date:
        conditions.append("s.sale_date <= %s")
        params.append(end_date)

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

    query = f"{JOINED_SELECT} {where_clause} ORDER BY s.sale_date DESC LIMIT %s OFFSET %s"
    sales = execute_query(query, (*params, size, offset))

    count_query = f"SELECT COUNT(*) as total FROM sales s JOIN products p ON s.product_id = p.product_id JOIN customers c ON s.customer_id = c.customer_id {where_clause}"
    total = execute_query(count_query, tuple(params))[0]["total"]

    return jsonify({
        "sales": sales,
        "page": page,
        "size": size,
        "total": total,
        "totalPages": (total + size - 1) // size
    })


@sales_bp.route("/<int:sale_id>", methods=["GET"])
def get_sale(sale_id):
    result = execute_query(f"{JOINED_SELECT} WHERE s.sale_id = %s", (sale_id,))
    if not result:
        return jsonify({"error": "Sale not found"}), 404
    return jsonify(result[0])


@sales_bp.route("", methods=["POST"])
def create_sale():
    data = request.get_json()

    required = ["sale_date", "product_id", "customer_id", "quantity"]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    product = execute_query("SELECT unit_price FROM products WHERE product_id = %s", (data["product_id"],))
    if not product:
        return jsonify({"error": "Invalid product_id"}), 400

    discount_pct = data.get("discount_pct", 0)
    unit_price = float(product[0]["unit_price"])
    revenue = round(unit_price * data["quantity"] * (1 - discount_pct / 100), 2)

    next_id_row = execute_query("SELECT COALESCE(MAX(sale_id), 0) + 1 as next_id FROM sales")
    sale_id = next_id_row[0]["next_id"]

    execute_query(
        """INSERT INTO sales (sale_id, sale_date, product_id, customer_id, quantity, discount_pct, revenue)
           VALUES (%s, %s, %s, %s, %s, %s, %s)""",
        (sale_id, data["sale_date"], data["product_id"], data["customer_id"],
         data["quantity"], discount_pct, revenue),
        fetch=False
    )

    return jsonify({"sale_id": sale_id, "revenue": revenue}), 201


@sales_bp.route("/<int:sale_id>", methods=["DELETE"])
def delete_sale(sale_id):
    existing = execute_query("SELECT sale_id FROM sales WHERE sale_id = %s", (sale_id,))
    if not existing:
        return jsonify({"error": "Sale not found"}), 404

    execute_query("DELETE FROM sales WHERE sale_id = %s", (sale_id,), fetch=False)
    return "", 204
