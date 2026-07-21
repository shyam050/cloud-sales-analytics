terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
    archive = {
      source  = "hashicorp/archive"
      version = "~> 2.4"
    }
  }

  # State is local for this project (no remote backend / S3 backend configured).
  # That's a deliberate simplification for a portfolio project run by a single
  # person from one laptop. In a team setting you'd use an S3 + DynamoDB backend
  # for shared state locking.
}

provider "aws" {
  region = var.aws_region
}
