# Look up the latest Amazon Linux 2023 AMI automatically - no hardcoded AMI ID
# that would go stale or be region-specific
data "aws_ami" "amazon_linux" {
  most_recent = true
  owners      = ["amazon"]

  filter {
    name   = "name"
    values = ["al2023-ami-*-x86_64"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

resource "aws_instance" "app_server" {
  ami                    = data.aws_ami.amazon_linux.id
  instance_type           = var.ec2_instance_type
  subnet_id                = aws_subnet.public.id
  vpc_security_group_ids   = [aws_security_group.ec2.id]
  key_name                 = var.key_pair_name

  user_data = templatefile("${path.module}/user_data.sh.tpl", {
    app_repo_url = var.app_repo_url
    db_host      = aws_db_instance.main.address
    db_user      = var.db_username
    db_password  = random_password.db_password.result
    db_name      = var.db_name
  })

  # Wait for RDS to exist before EC2 boots and tries to connect to it
  depends_on = [aws_db_instance.main]

  tags = {
    Name = "${var.project_name}-app-server"
  }
}
