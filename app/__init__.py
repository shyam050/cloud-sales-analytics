"""
Cloud Sales Analytics Platform — Flask application factory.
"""

import os
from flask import Flask
from flask_cors import CORS

from app.utils.db import init_db_pool


def create_app():
    app = Flask(__name__)

    app.config["DB_HOST"] = os.environ.get("DB_HOST", "localhost")
    app.config["DB_PORT"] = int(os.environ.get("DB_PORT", 3306))
    app.config["DB_USER"] = os.environ.get("DB_USER", "root")
    app.config["DB_PASSWORD"] = os.environ.get("DB_PASSWORD", "")
    app.config["DB_NAME"] = os.environ.get("DB_NAME", "sales_analytics")

    cors_origins = os.environ.get("CORS_ALLOWED_ORIGINS", "http://localhost:3000")
    CORS(app, origins=cors_origins.split(","))

    init_db_pool(app)

    from app.routes.health import health_bp
    from app.routes.products import products_bp
    from app.routes.customers import customers_bp
    from app.routes.sales import sales_bp
    from app.routes.analytics import analytics_bp

    app.register_blueprint(health_bp, url_prefix="/api/health")
    app.register_blueprint(products_bp, url_prefix="/api/products")
    app.register_blueprint(customers_bp, url_prefix="/api/customers")
    app.register_blueprint(sales_bp, url_prefix="/api/sales")
    app.register_blueprint(analytics_bp, url_prefix="/api/analytics")

    return app
