"""
Lambda function for the always-on serverless half of the architecture.

This serves cached analytics summaries from DynamoDB so that the public-facing
dashboard works even when the EC2/RDS half has been torn down (per the
apply-demo-destroy workflow for this project). A separate, one-time script
(cache_analytics.py) populates DynamoDB from the live Flask API while EC2/RDS
are up; after they're destroyed, this Lambda keeps serving that last snapshot.

This is also exactly the genuinely-free-forever part of the architecture:
Lambda + API Gateway + DynamoDB, matching the resume's separate bullet point
about that stack.
"""

import json
import os
import boto3
from decimal import Decimal

dynamodb = boto3.resource("dynamodb")
TABLE_NAME = os.environ.get("DYNAMODB_TABLE", "sales-analytics-cache")
table = dynamodb.Table(TABLE_NAME)


class DecimalEncoder(json.JSONEncoder):
    """DynamoDB returns numbers as Decimal, which json.dumps can't serialize natively."""
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)


def _response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET,OPTIONS",
        },
        "body": json.dumps(body, cls=DecimalEncoder),
    }


def handler(event, context):
    """
    Routes based on the API Gateway path. Each cached report is stored as a
    single DynamoDB item keyed by report_name, written by cache_analytics.py.

    Supported paths:
      GET /summary
      GET /revenue-trend
      GET /revenue-by-category
      GET /revenue-by-region
      GET /top-products
      GET /customer-segments
    """
    path = event.get("rawPath") or event.get("path", "")
    report_name = path.strip("/").split("/")[-1]

    valid_reports = {
        "summary", "revenue-trend", "revenue-by-category",
        "revenue-by-region", "top-products", "customer-segments"
    }

    if report_name not in valid_reports:
        return _response(404, {"error": f"Unknown report: {report_name}"})

    try:
        result = table.get_item(Key={"report_name": report_name})
    except Exception as e:
        return _response(500, {"error": f"DynamoDB read failed: {str(e)}"})

    item = result.get("Item")
    if not item:
        return _response(404, {
            "error": f"No cached data for '{report_name}' yet. Run cache_analytics.py first."
        })

    return _response(200, {
        "data": item.get("data"),
        "cached_at": item.get("cached_at"),
        "source": "dynamodb-cache"
    })
