#!/bin/bash
# Bootstrap script for the EC2 instance running the Flask API.
# Runs once automatically on first boot (AWS "user data").

set -e
exec > /var/log/user-data.log 2>&1

echo "=== Starting bootstrap $(date) ==="

# Update and install Python + git
dnf update -y
dnf install -y python3.11 python3.11-pip git

# Clone the app (replace with your actual repo URL before applying)
cd /home/ec2-user
git clone ${app_repo_url} app
cd app

# Install dependencies
python3.11 -m pip install -r requirements.txt

# Write environment variables for the app
cat > /home/ec2-user/app/.env <<EOF
DB_HOST=${db_host}
DB_PORT=3306
DB_USER=${db_user}
DB_PASSWORD=${db_password}
DB_NAME=${db_name}
CORS_ALLOWED_ORIGINS=*
EOF

chown -R ec2-user:ec2-user /home/ec2-user/app

# Create a systemd service so the app survives reboots and crashes
cat > /etc/systemd/system/sales-api.service <<EOF
[Unit]
Description=Sales Analytics Flask API
After=network.target

[Service]
Type=simple
User=ec2-user
WorkingDirectory=/home/ec2-user/app
EnvironmentFile=/home/ec2-user/app/.env
ExecStart=/usr/bin/python3.11 -m gunicorn -w 4 -b 0.0.0.0:8000 run:app
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable sales-api
systemctl start sales-api

echo "=== Bootstrap complete $(date) ==="
