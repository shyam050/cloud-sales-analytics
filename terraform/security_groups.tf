# Security group for the EC2 instance running the Flask API.
# Inbound: SSH only from your IP, HTTP/8000 open so you (and anyone you share
# the link with) can hit the API directly during the demo window, e.g.
# http://<ec2-public-ip>:8000/api/health. This is a separate, independent
# path from the API Gateway + Lambda stack in api_gateway.tf / lambda.tf —
# matching the resume's two separate bullet points rather than chaining them.
resource "aws_security_group" "ec2" {
  name        = "${var.project_name}-ec2-sg"
  description = "Security group for the Flask API EC2 instance"
  vpc_id      = aws_vpc.main.id

  ingress {
    description = "SSH from your IP only"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.my_ip]
  }

  ingress {
    description = "Flask API port"
    from_port   = 8000
    to_port     = 8000
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    description = "Allow all outbound"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.project_name}-ec2-sg"
  }
}

# Security group for RDS.
# Inbound: MySQL port 3306, but ONLY from the EC2 security group above —
# not from any IP range. This is the actual mechanism that makes RDS
# "securely isolated" — even if someone knew the private IP, they couldn't
# reach it without already being inside this specific security group.
resource "aws_security_group" "rds" {
  name        = "${var.project_name}-rds-sg"
  description = "Security group for RDS - only reachable from the EC2 app server"
  vpc_id      = aws_vpc.main.id

  ingress {
    description     = "MySQL from EC2 app server only"
    from_port        = 3306
    to_port           = 3306
    protocol          = "tcp"
    security_groups   = [aws_security_group.ec2.id]
  }

  egress {
    description = "Allow all outbound"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.project_name}-rds-sg"
  }
}
