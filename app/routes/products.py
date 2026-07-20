from flask import Blueprint, jsonify, request
from app.utils.db import execute_query

products_bp = Blueprint("products", __name__)


@products_bp.route("", methods=["GET"])
def list_products():
    category = request.args.get("category")
    page = int(request.args.get("page", 1))
    size = min(int(request.args.get("size", 20)), 100)
    offset = (page - 1) * size

    if category:
        query = "SELECT * FROM products WHERE category = %s ORDER BY product_id LIMIT %s OFFSET %s"
        params = (category, size, offset)
        count_query = "SELECT COUNT(*) as total FROM products WHERE category = %s"
        count_params = (category,)
    else:
        query = "SELECT * FROM products ORDER BY product_id LIMIT %s OFFSET %s"
        params = (size, offset)
        count_query = "SELECT COUNT(*) as total FROM products"
        count_params = ()

    products = execute_query(query, params)
    total = execute_query(count_query, count_params)[0]["total"]

    return jsonify({
        "products": products,
        "page": page,
        "size": size,
        "total": total,
        "totalPages": (total + size - 1) // size
    })


@products_bp.route("/<int:product_id>", methods=["GET"])
def get_product(product_id):
    result = execute_query("SELECT * FROM products WHERE product_id = %s", (product_id,))
    if not result:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(result[0])


@products_bp.route("/categories", methods=["GET"])
def list_categories():
    result = execute_query("SELECT DISTINCT category FROM products ORDER BY category")
    return jsonify([row["category"] for row in result])
