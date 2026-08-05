# Cloud Sales Analytics Platform

A cloud-based sales analytics platform built on AWS, demonstrating a hybrid architecture combining a Flask REST API on EC2 with a serverless layer using Lambda, API Gateway, and DynamoDB.

## Architecture

```
Browser
  │
  ├──→ CloudFront → S3 (static frontend)
  │
  └──→ API Gateway → Lambda → DynamoDB
            (cached analytics reports)

──── EC2/RDS application layer ────

EC2 t3.micro (public subnet)     →    RDS MySQL db.t3.micro (private subnet)
Flask REST API + Gunicorn              No public access
                                       Only reachable from EC2 security group
```

**Two independent layers:**

- **Serverless layer** — API Gateway + Lambda + DynamoDB serves cached analytics snapshots.
- **EC2/RDS layer** — Full Flask REST API backed by MySQL in a private VPC subnet. Provisioned for demo and removed afterward to minimize costs.

## Tech Stack

| Layer            | Technology                                                      |
| ---------------- | --------------------------------------------------------------- |
| Frontend hosting | AWS S3 + CloudFront                                             |
| Serverless API   | AWS Lambda (Python 3.12) + API Gateway (HTTP API)               |
| Analytics cache  | AWS DynamoDB (PAY_PER_REQUEST)                                  |
| Application API  | Flask 3.0 + Gunicorn on EC2 t3.micro                            |
| Database         | MySQL 8.0 on RDS db.t3.micro (private subnet, no public access) |
| Networking       | Custom VPC, public + private subnets, security groups           |
| Data             | 50,000 synthetic sales transactions, 2-year range               |

## Key Features

- **DB-side aggregation** — all analytics queries use `GROUP BY` + `SUM` in MySQL, not application-side loops. Monthly revenue trends, category breakdowns, and regional performance are aggregated at the database level
- **Private VPC isolation** — RDS is in a private subnet with no public access. Reachable only from the EC2 security group on port 3306
- **Connection pooling** — MySQL connection pool (size 10) on the Flask API reuses database connections across requests
- **Evergreen demo data** — analytics date filters are anchored to `MAX(sale_date)` in the dataset, not `CURDATE()`. The dashboard stays populated regardless of when it is viewed
- **Lambda fallback** — after EC2/RDS are removed, the Lambda layer can serve the last cached analytics snapshot from DynamoDB

## Analytics Endpoints

| Endpoint                   | Description                                                 |
| -------------------------- | ----------------------------------------------------------- |
| `GET /summary`             | Total orders, revenue, avg order value, unique customers    |
| `GET /revenue-trend`       | Monthly revenue for the last 12 months                      |
| `GET /revenue-by-category` | Revenue breakdown by product category                       |
| `GET /revenue-by-region`   | Revenue breakdown by region (North/South/East/West/Central) |
| `GET /top-products`        | Top N products by revenue                                   |
| `GET /customer-segments`   | Enterprise vs SMB vs Individual breakdown                   |

## Full REST API (when EC2/RDS are live)

| Method | Endpoint                             | Description                                             |
| ------ | ------------------------------------ | ------------------------------------------------------- |
| GET    | `/api/health`                        | Health check                                            |
| GET    | `/api/products`                      | Product catalog with category filter + pagination       |
| GET    | `/api/products/categories`           | Distinct product categories                             |
| GET    | `/api/customers`                     | Customers with region + segment filter                  |
| GET    | `/api/sales`                         | Sales with date/region/category filters, paginated      |
| POST   | `/api/sales`                         | Create a sale (auto-calculates revenue from unit price) |
| DELETE | `/api/sales/{id}`                    | Delete a sale                                           |
| GET    | `/api/analytics/summary`             | KPI totals                                              |
| GET    | `/api/analytics/revenue-trend`       | Monthly revenue, for line chart                         |
| GET    | `/api/analytics/revenue-by-category` | For pie/bar chart                                       |
| GET    | `/api/analytics/revenue-by-region`   | Regional breakdown                                      |
| GET    | `/api/analytics/top-products`        | Product leaderboard                                     |
| GET    | `/api/analytics/customer-segments`   | Segment breakdown                                       |

## Synthetic Data

```bash
python data/generate_data.py --rows 50000 --customers 2000 --output ./data
```

Produces 50,000 transactions across:

- **34 products** in 5 categories (Electronics, Furniture, Software, Office Supplies, Accessories)
- **2,000 customers** across 5 Indian regions
- **3 customer segments** (Enterprise 20%, SMB 35%, Individual 45%)
- **2 years of history** with seasonal weighting
- Product pricing ranges defined in the synthetic data generator

## Project Structure

```
cloud-sales-analytics/
├── app/                        # Flask application
│   ├── routes/
│   │   ├── analytics.py        # Dashboard aggregation endpoints
│   │   ├── sales.py            # Sales CRUD
│   │   ├── products.py         # Product catalog
│   │   ├── customers.py        # Customer records
│   │   └── health.py           # Health check (for EC2 deployment)
│   └── utils/db.py             # MySQL connection pool
├── lambda/
│   └── analytics_handler.py    # Lambda function — serves DynamoDB cache
├── data/
│   ├── generate_data.py        # Synthetic data generator
│   └── schema.sql              # MySQL schema with indexes
├── scripts/
│   ├── load_data.py            # CSV → MySQL batch loader
│   └── cache_analytics.py      # Snapshots live API data into DynamoDB
├── requirements.txt
├── run.py                      # Gunicorn entry point
└── .env.example
```

## Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Generate synthetic data
python data/generate_data.py --rows 50000 --customers 2000 --output ./data

# Set up MySQL schema
mysql -u root -p < data/schema.sql

# Load data
python scripts/load_data.py --user root --password yourpassword --data-dir ./data

# Configure environment
cp .env.example .env
# Edit .env with your MySQL credentials

# Run Flask API
python run.py
# API on http://localhost:8000
```
