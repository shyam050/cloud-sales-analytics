# Package the Lambda function code into a zip Terraform can upload.
# archive_file is a "data" source - it runs at plan time, zipping
# lambda/analytics_handler.py from the project root automatically.
data "archive_file" "lambda_zip" {
  type        = "zip"
  source_file = "${path.module}/../lambda/analytics_handler.py"
  output_path = "${path.module}/build/analytics_handler.zip"
}

resource "aws_iam_role" "lambda_exec" {
  name = "${var.project_name}-lambda-exec-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action    = "sts:AssumeRole"
      Effect    = "Allow"
      Principal = { Service = "lambda.amazonaws.com" }
    }]
  })
}

# Basic CloudWatch Logs permissions - standard for every Lambda
resource "aws_iam_role_policy_attachment" "lambda_logs" {
  role       = aws_iam_role.lambda_exec.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

# Scoped DynamoDB read access - only GetItem on this one table, not full access
resource "aws_iam_role_policy" "lambda_dynamodb_read" {
  name = "${var.project_name}-lambda-dynamodb-read"
  role = aws_iam_role.lambda_exec.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["dynamodb:GetItem"]
      Resource = aws_dynamodb_table.analytics_cache.arn
    }]
  })
}

resource "aws_lambda_function" "analytics" {
  function_name = "${var.project_name}-analytics-handler"
  role          = aws_iam_role.lambda_exec.arn
  handler       = "analytics_handler.handler"
  runtime       = "python3.12"
  timeout       = 10
  memory_size   = 128 # smallest size - this function does one fast DynamoDB read

  filename         = data.archive_file.lambda_zip.output_path
  source_code_hash = data.archive_file.lambda_zip.output_base64sha256

  environment {
    variables = {
      DYNAMODB_TABLE = aws_dynamodb_table.analytics_cache.name
    }
  }

  tags = {
    Name = "${var.project_name}-analytics-handler"
  }
}
