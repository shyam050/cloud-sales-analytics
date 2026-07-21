variable "aws_region" {
  description = "AWS region to deploy into"
  type        = string
  default     = "ap-south-1" # Mumbai
}

variable "project_name" {
  description = "Short name used as a prefix on all resources"
  type        = string
  default     = "sales-analytics"
}

variable "vpc_cidr" {
  description = "CIDR block for the VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "public_subnet_cidr" {
  description = "CIDR block for the public subnet (EC2 lives here)"
  type        = string
  default     = "10.0.1.0/24"
}

variable "private_subnet_cidr" {
  description = "CIDR block for the private subnet (RDS lives here)"
  type        = string
  default     = "10.0.2.0/24"
}

variable "private_subnet_cidr_2" {
  description = "CIDR block for a second private subnet (RDS requires 2 AZs for its subnet group, even single-AZ deployments)"
  type        = string
  default     = "10.0.3.0/24"
}

variable "db_name" {
  description = "Database name"
  type        = string
  default     = "sales_analytics"
}

variable "db_username" {
  description = "Master username for RDS"
  type        = string
  default     = "sales_admin"
}

variable "db_instance_class" {
  description = "RDS instance class - t3.micro is free-tier eligible"
  type        = string
  default     = "db.t3.micro"
}

variable "ec2_instance_type" {
  description = "EC2 instance type - t3.micro is free-tier eligible"
  type        = string
  default     = "t3.micro"
}

variable "my_ip" {
  description = "Your home/laptop public IP in CIDR form (e.g. 49.x.x.x/32), used to restrict SSH access. Get yours from https://checkip.amazonaws.com"
  type        = string
}

variable "key_pair_name" {
  description = "Name of an existing EC2 key pair for SSH access, created in the AWS console under EC2 > Key Pairs"
  type        = string
}

variable "app_repo_url" {
  description = "Git URL of your Flask app repo, e.g. https://github.com/youruser/cloud-sales-analytics.git - EC2 clones this on boot"
  type        = string
}
