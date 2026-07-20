"""
MySQL connection pool setup. A pool avoids the overhead of opening a new
TCP connection to RDS on every request, which matters once this is behind
an Auto Scaling Group taking real concurrent traffic.
"""

import mysql.connector
from mysql.connector import pooling

_pool = None


def init_db_pool(app):
    global _pool
    _pool = pooling.MySQLConnectionPool(
        pool_name="sales_pool",
        pool_size=10,
        host=app.config["DB_HOST"],
        port=app.config["DB_PORT"],
        user=app.config["DB_USER"],
        password=app.config["DB_PASSWORD"],
        database=app.config["DB_NAME"],
        autocommit=False
    )


def get_connection():
    if _pool is None:
        raise RuntimeError("DB pool not initialized. Call init_db_pool(app) first.")
    return _pool.get_connection()


def execute_query(query, params=None, fetch=True):
    """Run a query against a pooled connection, returning rows as dicts."""
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        if fetch:
            result = cursor.fetchall()
        else:
            conn.commit()
            result = cursor.lastrowid
        cursor.close()
        return result
    finally:
        conn.close()
