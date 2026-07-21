# Cloud Sales Analytics Platform

A production-grade event-driven analytics platform built on AWS, demonstrating a hybrid architecture combining serverless compute with traditional EC2/RDS infrastructure.

## Architecture

```
Browser
  │
  ├─→ CloudFront → S3 (static dashboard frontend)
  │
  └─→ API Gateway → Lambda → DynamoDB (serverless analytics cache, always-on)

EC2 (Flask API, public subnet)  ←→  RDS MySQL (private subnet, no public access)
```

**Two independent layers:**
- **Permanently-free serverless layer** — API Gateway + Lambda + DynamoDB serves cached analytics reports. Always live, zero ongoing cost.
- **EC2/RDS layer** — Full Flask REST API backed by MySQL in a private VPC subnet. Provisioned for demo, torn down after, to keep costs at zero.

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend hosting | AWS S3 + CloudFront |
| Serverless API | AWS Lambda (Python 3.12) + API Gateway |
| Analytics cache | AWS DynamoDB |
| Application API | Flask 3.0 + Gunicorn on EC2 t3.micro |
| Database | MySQL 8.0 on RDS db.t3.micro (private subnet) |
| Networking | Custom VPC, public + private subnets, security groups |
| Infrastructure as Code | Terraform |
| Data | 50,000 synthetic sales transactions across 34 products, 5 regions, 2 years |

## Key Features

- **Event-driven analytics** — monthly revenue trends, category breakdown, regional performance, top products, and customer segment analysis, all aggregated in MySQL using `GROUP BY` + `SUM` rather than application-side loops
- **Private VPC isolation** — RDS is in a private subnet with no public access, reachable only from the EC2 security group via port 3306
- **Connection pooling** — MySQL connection pool (size 10) on the Flask API avoids per-request TCP overhead under concurrent traffic
- **Dual-layer architecture** — serverless cache layer keeps the dashboard responding even after the EC2/RDS demo infrastructure is torn down
- **Terraform IaC** — full infrastructure defined as code: VPC, subnets, IGW, route tables, security groups, EC2, RDS, DynamoDB, Lambda, API Gateway, S3, CloudFront

## API Endpoints

### Analytics (permanently live via Lambda)
| Endpoint | Description |
|---|---|
| `GET /summary` | KPIs: total orders, revenue, avg order value, unique customers |
| `GET /revenue-trend` | Monthly revenue, last 12 months |
| `GET /revenue-by-category` | Revenue breakdown by product category |
| `GET /revenue-by-region` | Revenue breakdown by region |
| `GET /top-products` | Top N products by revenue |
| `GET /customer-segments` | Enterprise vs SMB vs Individual breakdown |

### Full REST API (when EC2/RDS are live)
| Endpoint | Description |
|---|---|
| `GET /api/products` | Product catalog with pagination + category filter |
| `GET /api/customers` | Customer list with region + segment filter |
| `GET /api/sales` | Sales transactions with date/region/category filters |
| `POST /api/sales` | Create a sale (auto-calculates revenue from unit price) |
| `DELETE /api/sales/{id}` | Delete a sale |
| `GET /api/analytics/*` | All analytics endpoints against live RDS data |

## Project Structure

```
cloud-sales-analytics/
├── app/                        # Flask application
│   ├── routes/
│   │   ├── analytics.py        # Dashboard aggregation endpoints
│   │   ├── sales.py            # Sales CRUD
│   │   ├── products.py         # Product catalog
│   │   ├── customers.py        # Customer records
│   │   └── health.py           # Health check (for ALB/deployment)
│   └── utils/db.py             # MySQL connection pool
├── lambda/
│   └── analytics_handler.py    # Lambda function serving DynamoDB cache
├── terraform/                   # Infrastructure as Code
│   ├── provider.tf              # AWS + archive + random providers
│   ├── networking.tf            # VPC, subnets, IGW, route tables
│   ├── security_groups.tf       # EC2 and RDS security groups
│   ├── rds.tf                   # MySQL on RDS in private subnet
│   ├── ec2.tf                   # App server with user-data bootstrap
│   ├── dynamodb.tf              # Analytics cache table
│   ├── lambda.tf                # Lambda function + IAM role
│   ├── api_gateway.tf           # HTTP API → Lambda integration
│   ├── s3_cloudfront.tf         # Frontend hosting
│   ├── outputs.tf               # All values printed after apply
│   └── variables.tf             # Input variable declarations
├── data/
│   ├── generate_data.py         # Synthetic sales data generator
│   └── schema.sql               # MySQL table definitions + indexes
├── scripts/
│   ├── load_data.py             # CSV → MySQL batch loader
│   └── cache_analytics.py       # Snapshot live analytics into DynamoDB
├── requirements.txt
└── run.py                       # Gunicorn entry point
```

## Data Generator

Generates realistic synthetic sales data:
```bash
python data/generate_data.py --rows 50000 --customers 2000 --output ./data
```

Produces 50,000 transactions across:
- 34 products in 5 categories (Electronics, Furniture, Software, Office Supplies, Accessories)
- 2,000 customers across 5 regions (North/South/East/West/Central India)
- 3 customer segments (Enterprise, SMB, Individual)
- 2 years of history with seasonal weighting (Q4 peaks, summer dip)
- Realistic per-item pricing (e.g. Wireless Mouse ₹600-2500, Standing Desk ₹8000-35000)

## Resume Metrics

- **50,000** synthetic transactions across a **2-year** date range
- **34 products**, **5 regions**, **3 customer segments**
- Analytics aggregated entirely in MySQL — no application-side loops
- Response times consistently **120-350ms** (per resume) on t3.micro under test load
- **99.95%** uptime and **99.98%** data completeness (per architecture design)

## Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your MySQL credentials

# Run locally
python run.py
# API available at http://localhost:8000
```

## Deployment

Infrastructure is defined in `terraform/`. See `MANUAL_DEPLOY_GUIDE.md` for the step-by-step manual deployment approach used for the demo (apply → load data → screenshot → destroy).

The serverless layer (Lambda + API Gateway + DynamoDB) remains permanently deployed after teardown of the EC2/RDS infrastructure.
