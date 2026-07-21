# Using API Gateway HTTP API (v2), not the older REST API (v1) - it's
# simpler, cheaper, and the current AWS-recommended default for new projects
# fronting a single Lambda function.
resource "aws_apigatewayv2_api" "analytics" {
  name          = "${var.project_name}-analytics-api"
  protocol_type = "HTTP"

  cors_configuration {
    allow_origins = ["*"]
    allow_methods = ["GET", "OPTIONS"]
    allow_headers = ["content-type"]
  }
}

resource "aws_apigatewayv2_integration" "lambda" {
  api_id                 = aws_apigatewayv2_api.analytics.id
  integration_type        = "AWS_PROXY"
  integration_uri          = aws_lambda_function.analytics.invoke_arn
  payload_format_version   = "2.0"
}

# Single catch-all route - the Lambda function itself inspects the path
# and decides which cached report to serve (see analytics_handler.py)
resource "aws_apigatewayv2_route" "analytics" {
  api_id    = aws_apigatewayv2_api.analytics.id
  route_key = "GET /{report+}"
  target    = "integrations/${aws_apigatewayv2_integration.lambda.id}"
}

resource "aws_apigatewayv2_stage" "default" {
  api_id      = aws_apigatewayv2_api.analytics.id
  name        = "$default"
  auto_deploy = true
}

resource "aws_lambda_permission" "apigw" {
  statement_id  = "AllowAPIGatewayInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.analytics.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_apigatewayv2_api.analytics.execution_arn}/*/*"
}
