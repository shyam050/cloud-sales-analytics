from flask import Blueprint, jsonify, request
from app.utils.db import execute_query

customers_bp = Blueprint("customers", __name__)


@customers_bp.route("", methods=["GET"])
def list_customers():
    region = request.args.get("region")
    segment = request.args.get("segment")
    page = int(request.args.get("page", 1))
    size = min(int(request.args.get("size", 20)), 100)
    offset = (page - 1) * size

    conditions = []
    params = []
    if region:
        conditions.append("region = %s")
        params.append(region)
    if segment:
        conditions.append("segment = %s")
        params.append(segment)

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

    query = f"SELECT * FROM customers {where_clause} ORDER BY customer_id LIMIT %s OFFSET %s"
    customers = execute_query(query, (*params, size, offset))

    count_query = f"SELECT COUNT(*) as total FROM customers {where_clause}"
    total = execute_query(count_query, tuple(params))[0]["total"]

    return jsonify({
        "customers": customers,
        "page": page,
        "size": size,
        "total": total,
        "totalPages": (total + size - 1) // size
    })


@customers_bp.route("/<int:customer_id>", methods=["GET"])
def get_customer(customer_id):
    result = execute_query("SELECT * FROM customers WHERE customer_id = %s", (customer_id,))
    if not result:
        return jsonify({"error": "Customer not found"}), 404
    return jsonify(result[0])


@customers_bp.route("/regions", methods=["GET"])
def list_regions():
    result = execute_query("SELECT DISTINCT region FROM customers ORDER BY region")
    return jsonify([row["region"] for row in result])
