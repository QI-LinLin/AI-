#!/bin/bash

# Running Hub 工作流服务 - 腾讯云部署脚本

set -e

echo "🚀 开始在腾讯云服务器部署 Running Hub 工作流服务..."

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 检查是否为root用户
if [[ $EUID -eq 0 ]]; then
   echo -e "${RED}请不要使用root用户运行此脚本${NC}"
   echo "建议创建普通用户: adduser deploy && usermod -aG sudo deploy"
   exit 1
fi

# 获取服务器外网IP
SERVER_IP=$(curl -s http://checkip.amazonaws.com/ || curl -s http://ipinfo.io/ip)
echo -e "${BLUE}服务器外网IP: ${SERVER_IP}${NC}"

# 1. 系统更新和基础软件安装
echo -e "${YELLOW}📦 更新系统并安装基础软件...${NC}"
sudo apt update && sudo apt upgrade -y
sudo apt install -y curl wget git vim htop ufw nginx certbot python3-certbot-nginx

# 2. 安装Docker
echo -e "${YELLOW}🐳 安装Docker...${NC}"
if ! command -v docker &> /dev/null; then
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    sudo usermod -aG docker $USER
    rm get-docker.sh
    echo -e "${GREEN}Docker安装完成${NC}"
else
    echo -e "${GREEN}Docker已安装${NC}"
fi

# 3. 安装Docker Compose
echo -e "${YELLOW}📦 安装Docker Compose...${NC}"
if ! command -v docker-compose &> /dev/null; then
    sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
    echo -e "${GREEN}Docker Compose安装完成${NC}"
else
    echo -e "${GREEN}Docker Compose已安装${NC}"
fi

# 4. 配置防火墙
echo -e "${YELLOW}🔥 配置防火墙...${NC}"
sudo ufw --force enable
sudo ufw allow ssh
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 5001/tcp
echo -e "${GREEN}防火墙配置完成${NC}"

# 5. 创建项目目录
echo -e "${YELLOW}📁 创建项目目录...${NC}"
PROJECT_DIR="/home/$USER/running-hub-workflow"
mkdir -p $PROJECT_DIR
cd $PROJECT_DIR

# 6. 检查环境变量文件
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚙️ 创建环境变量文件...${NC}"
    cat > .env << EOF
# Running Hub API配置
RUNNING_HUB_API_KEY=your_api_key_here

# 服务配置
PORT=5001
DEBUG=False
SERVER_IP=${SERVER_IP}

# SSL配置
DOMAIN=your-domain.com
EMAIL=your-email@example.com
EOF
    echo -e "${RED}请编辑 .env 文件设置你的配置:${NC}"
    echo "  - RUNNING_HUB_API_KEY: 你的Running Hub API密钥"
    echo "  - DOMAIN: 你的域名（可选，用于HTTPS）"
    echo "  - EMAIL: 你的邮箱（用于SSL证书）"
    echo ""
    echo -e "${YELLOW}编辑命令: nano .env${NC}"
    read -p "按回车键继续..."
fi

# 7. 创建必要目录
echo -e "${YELLOW}📁 创建应用目录...${NC}"
mkdir -p uploads outputs logs

# 8. 创建腾讯云优化的Docker Compose配置
echo -e "${YELLOW}🐳 创建Docker Compose配置...${NC}"
cat > docker-compose-cloud.yml << 'EOF'
version: '3.8'

services:
  running-hub-workflow-api:
    build: .
    container_name: running-hub-workflow
    restart: unless-stopped
    environment:
      - RUNNING_HUB_API_KEY=${RUNNING_HUB_API_KEY}
      - PORT=5001
      - DEBUG=False
    volumes:
      - ./uploads:/app/uploads
      - ./outputs:/app/outputs
      - ./logs:/app/logs
      - ./Nano_Banana，人物一致性变换动作.json:/app/Nano_Banana，人物一致性变换动作.json
      - ./Nano-banana双图人物一致性.json:/app/Nano-banana双图人物一致性.json
    networks:
      - workflow-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5001/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 60s
    command: ["gunicorn", "--bind", "0.0.0.0:5001", "--workers", "2", "--timeout", "600", "--access-logfile", "/app/logs/access.log", "--error-logfile", "/app/logs/error.log", "workflow_web_app:app"]

  nginx:
    image: nginx:alpine
    container_name: nginx-workflow
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx-cloud.conf:/etc/nginx/nginx.conf:ro
      - ./uploads:/var/www/uploads:ro
      - ./outputs:/var/www/outputs:ro
      - ./logs/nginx:/var/log/nginx
      - /etc/letsencrypt:/etc/letsencrypt:ro
    depends_on:
      - running-hub-workflow-api
    networks:
      - workflow-network

networks:
  workflow-network:
    driver: bridge
EOF

# 9. 创建腾讯云优化的Nginx配置
echo -e "${YELLOW}🌐 创建Nginx配置...${NC}"
cat > nginx-cloud.conf << 'EOF'
events {
    worker_connections 1024;
}

http {
    include       /etc/nginx/mime.types;
    default_type  application/octet-stream;

    # 日志格式
    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" '
                    '"$http_user_agent" "$http_x_forwarded_for"';

    access_log /var/log/nginx/access.log main;
    error_log /var/log/nginx/error.log;

    # 基本设置
    sendfile on;
    tcp_nopush on;
    tcp_nodelay on;
    keepalive_timeout 65;
    types_hash_max_size 2048;
    client_max_body_size 100M;
    server_tokens off;

    # Gzip压缩
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_comp_level 6;
    gzip_types
        text/plain
        text/css
        text/xml
        text/javascript
        application/json
        application/javascript
        application/xml+rss
        application/atom+xml
        image/svg+xml;

    # 安全头
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";

    # 上游服务器
    upstream workflow_backend {
        server running-hub-workflow-api:5001;
        keepalive 32;
    }

    # HTTP服务器（重定向到HTTPS）
    server {
        listen 80;
        server_name _;
        
        # Let's Encrypt验证
        location /.well-known/acme-challenge/ {
            root /var/www/certbot;
        }
        
        # 重定向到HTTPS
        location / {
            return 301 https://$host$request_uri;
        }
    }

    # HTTPS服务器
    server {
        listen 443 ssl http2;
        server_name _;

        # SSL配置
        ssl_certificate /etc/letsencrypt/live/your-domain/fullchain.pem;
        ssl_certificate_key /etc/letsencrypt/live/your-domain/privkey.pem;
        ssl_session_timeout 1d;
        ssl_session_cache shared:SSL:50m;
        ssl_session_tickets off;

        # 现代SSL配置
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;
        ssl_prefer_server_ciphers off;

        # HSTS
        add_header Strict-Transport-Security "max-age=63072000" always;

        # API代理
        location /api/ {
            proxy_pass http://workflow_backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_set_header Connection "";
            proxy_http_version 1.1;
            
            # 超时设置
            proxy_connect_timeout 600s;
            proxy_send_timeout 600s;
            proxy_read_timeout 600s;
        }

        # 健康检查
        location /health {
            proxy_pass http://workflow_backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # 静态文件 - 上传的图片
        location /uploads/ {
            alias /var/www/uploads/;
            expires 7d;
            add_header Cache-Control "public, immutable";
            add_header Access-Control-Allow-Origin "*";
        }

        # 静态文件 - 输出结果
        location /outputs/ {
            alias /var/www/outputs/;
            expires 7d;
            add_header Cache-Control "public, immutable";
            add_header Access-Control-Allow-Origin "*";
        }

        # 主页和静态资源
        location / {
            proxy_pass http://workflow_backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_set_header Connection "";
            proxy_http_version 1.1;
        }
    }

    # HTTP fallback (如果没有SSL证书)
    server {
        listen 80 default_server;
        server_name _;

        # API代理
        location /api/ {
            proxy_pass http://workflow_backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            
            # 超时设置
            proxy_connect_timeout 600s;
            proxy_send_timeout 600s;
            proxy_read_timeout 600s;
        }

        # 健康检查
        location /health {
            proxy_pass http://workflow_backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # 静态文件
        location /uploads/ {
            alias /var/www/uploads/;
            expires 7d;
            add_header Cache-Control "public, immutable";
        }

        location /outputs/ {
            alias /var/www/outputs/;
            expires 7d;
            add_header Cache-Control "public, immutable";
        }

        # 主页
        location / {
            proxy_pass http://workflow_backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
}
EOF

echo -e "${GREEN}✅ 腾讯云部署脚本配置完成！${NC}"
echo ""
echo -e "${BLUE}📋 接下来的步骤:${NC}"
echo "1. 编辑 .env 文件设置你的配置"
echo "2. 上传你的工作流JSON文件到当前目录"
echo "3. 上传项目代码文件"
echo "4. 运行: ./tencent-cloud-deploy.sh start"
echo ""
echo -e "${YELLOW}💡 提示:${NC}"
echo "- 服务器IP: ${SERVER_IP}"
echo "- 项目目录: ${PROJECT_DIR}"
echo "- 如需域名和HTTPS，请先配置DNS解析" 