# Random password for the RDS master user, generated fresh each apply
# (stored in Terraform state - keep terraform.tfstate out of git, see .gitignore)
resource "random_password" "db_password" {
  length  = 20
  special = true
  # This password gets written into a .env file (via a bash heredoc in
  # user_data.sh.tpl) which systemd then reads via EnvironmentFile=. Both of
  # those contexts treat several common "special" characters specially:
  #   $ triggers variable expansion, # starts a comment (truncating
  #   everything after it), and = / " / ' can break key=value parsing.
  # Restricting to these four avoids all of that while still giving the
  # password real entropy beyond alphanumeric.
  override_special = "^.~,"
}

resource "aws_db_subnet_group" "main" {
  name       = "${var.project_name}-db-subnet-group"
  subnet_ids = [aws_subnet.private_a.id, aws_subnet.private_b.id]

  tags = {
    Name = "${var.project_name}-db-subnet-group"
  }
}

resource "aws_db_instance" "main" {
  identifier     = "${var.project_name}-db"
  engine         = "mysql"
  engine_version = "8.0"

  instance_class    = var.db_instance_class
  allocated_storage = 20 # GB - within free tier (up to 20GB)
  storage_type      = "gp2"

  db_name  = var.db_name
  username = var.db_username
  password = random_password.db_password.result

  db_subnet_group_name   = aws_db_subnet_group.main.name
  vpc_security_group_ids = [aws_security_group.rds.id]

  # No public access — this combined with the security group rule above is
  # what makes this "securely isolated within a private VPC subnet"
  publicly_accessible = false

  # Single-AZ (not Multi-AZ) — keeps this within free-tier / lowest cost,
  # appropriate for a portfolio demo rather than a production HA database
  multi_az = false

  # Skip final snapshot on destroy — we WANT clean, fast teardown for the
  # apply-demo-destroy workflow. In production you'd never set this to true.
  skip_final_snapshot = true

  # Minimal backup retention - this is a short-lived demo database
  backup_retention_period = 0

  # Disable deletion protection so `terraform destroy` can actually tear it down
  deletion_protection = false

  tags = {
    Name = "${var.project_name}-db"
  }
}
