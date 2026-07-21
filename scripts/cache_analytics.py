"""
Run this ONCE on demo day, while the EC2/RDS half is still up, to snapshot
every analytics report into DynamoDB. After that, the Lambda layer serves
this cached snapshot forever, even after you `terraform destroy` the EC2/RDS
infrastructure.

Usage:
  python cache_analytics.py --api-url http://<ec2-public-ip>:8000/api
"""

import argparse
import boto3
import requests
from datetime import datetime, timezone

REPORTS = {
    "summary": "/analytics/summary?monthsBack=12",
    "revenue-trend": "/analytics/revenue-trend?monthsBack=12",
    "revenue-by-category": "/analytics/revenue-by-category?monthsBack=12",
    "revenue-by-region": "/analytics/revenue-by-region?monthsBack=12",
    "top-products": "/analytics/top-products?limit=10&monthsBack=12",
    "customer-segments": "/analytics/customer-segments?monthsBack=12",
}


def main():
    parser = argparse.ArgumentParser(description="Snapshot live analytics into DynamoDB")
    parser.add_argument("--api-url", required=True, help="Base URL of the live Flask API, e.g. http://1.2.3.4:8000/api")
    parser.add_argument("--table", default="sales-analytics-cache", help="DynamoDB table name")
    parser.add_argument("--region", default="ap-south-1")
    args = parser.parse_args()

    dynamodb = boto3.resource("dynamodb", region_name=args.region)
    table = dynamodb.Table(args.table)

    now = datetime.now(timezone.utc).isoformat()

    for report_name, path in REPORTS.items():
        url = f"{args.api_url.rstrip('/')}{path}"
        print(f"Fetching {report_name} from {url} ...")

        response = requests.get(url, timeout=15)
        response.raise_for_status()
        data = response.json()

        table.put_item(Item={
            "report_name": report_name,
            "data": data,
            "cached_at": now
        })
        print(f"  Cached {report_name} ({len(str(data))} bytes)")

    print(f"\nAll {len(REPORTS)} reports cached as of {now}")
    print("Lambda will now serve these even after EC2/RDS are destroyed.")


if __name__ == "__main__":
    main()
