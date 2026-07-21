output "ec2_public_ip" {
  description = "Public IP of the EC2 instance running the Flask API - use this to SSH in and to point cache_analytics.py at"
  value       = aws_instance.app_server.public_ip
}

output "ec2_ssh_command" {
  description = "Ready-to-use SSH command"
  value       = "ssh -i /path/to/${var.key_pair_name}.pem ec2-user@${aws_instance.app_server.public_ip}"
}

output "flask_api_url" {
  description = "Base URL of the live Flask API for smoke testing"
  value       = "http://${aws_instance.app_server.public_ip}:8000/api"
}

output "rds_endpoint" {
  description = "RDS endpoint address (only reachable from inside the VPC, i.e. from the EC2 instance)"
  value       = aws_db_instance.main.address
}

output "rds_password" {
  description = "Generated RDS master password"
  value       = random_password.db_password.result
  sensitive   = true
}

output "s3_bucket_name" {
  description = "S3 bucket name for uploading the frontend build"
  value       = aws_s3_bucket.frontend.id
}

output "cloudfront_url" {
  description = "Public URL of the dashboard frontend, this is the permanent link to put on your resume"
  value       = "https://${aws_cloudfront_distribution.frontend.domain_name}"
}

output "api_gateway_url" {
  description = "Permanent serverless API URL (Lambda + DynamoDB cache) - stays live after EC2/RDS are destroyed"
  value       = aws_apigatewayv2_api.analytics.api_endpoint
}

output "dynamodb_table_name" {
  description = "DynamoDB table name, used by scripts/cache_analytics.py"
  value       = aws_dynamodb_table.analytics_cache.name
}
