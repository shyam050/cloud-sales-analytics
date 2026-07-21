# DynamoDB table holding cached analytics report snapshots.
# Populated once by scripts/cache_analytics.py while EC2/RDS are live;
# served forever afterward by the Lambda function below.
resource "aws_dynamodb_table" "analytics_cache" {
  name         = "sales-analytics-cache"
  billing_mode = "PAY_PER_REQUEST" # no capacity to provision/forget about - free at this scale
  hash_key     = "report_name"

  attribute {
    name = "report_name"
    type = "S"
  }

  tags = {
    Name = "${var.project_name}-analytics-cache"
  }
}
