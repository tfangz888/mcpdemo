# MCP Server & Client 部署指南

本文档详细说明如何在不同环境中部署MCP服务器和客户端。

## 目录

1. [本地开发部署](#本地开发部署)
2. [生产环境部署](#生产环境部署)
3. [Docker容器部署](#docker容器部署)
4. [云服务部署](#云服务部署)
5. [负载均衡和高可用](#负载均衡和高可用)
6. [监控和日志](#监控和日志)

## 本地开发部署

### 快速启动

```bash
# 1. 克隆或下载项目
git clone <repository-url>
cd mcp

# 2. 安装依赖
pip install --user fastmcp fastapi uvicorn httpx sse-starlette

# 3. 启动服务器
cd mcpservice1
python server_simple.py  # 使用简化版本（推荐用于开发）
# 或
python server.py         # 使用完整版本（需要完整FastMCP）

# 4. 测试客户端（另开终端）
cd mcpclient1
python client.py         # 自动化测试
python client.py --interactive  # 交互模式
```

### 开发环境配置

```bash
# 使用虚拟环境（推荐）
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

pip install -r requirements.txt

# 设置环境变量（可选）
export MCP_HOST=0.0.0.0
export MCP_PORT=8000
export MCP_LOG_LEVEL=INFO
```

## 生产环境部署

### 系统要求

- Python 3.8+
- 至少 512MB RAM
- 磁盘空间: 100MB+
- 网络端口: 8000 (默认)

### 1. 系统准备

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-pip python3-venv nginx

# CentOS/RHEL
sudo yum install python3 python3-pip nginx

# 创建专用用户
sudo useradd -m -s /bin/bash mcpuser
sudo su - mcpuser
```

### 2. 应用部署

```bash
# 创建应用目录
mkdir -p /opt/mcp
cd /opt/mcp

# 复制项目文件
cp -r /path/to/your/mcp/* .

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install --upgrade pip
pip install -r requirements.txt

# 创建配置文件
cat > config.py << 'EOF'
import os

# 服务器配置
HOST = os.getenv('MCP_HOST', '127.0.0.1')
PORT = int(os.getenv('MCP_PORT', 8000))
WORKERS = int(os.getenv('MCP_WORKERS', 4))
LOG_LEVEL = os.getenv('MCP_LOG_LEVEL', 'info')

# 安全配置
SECRET_KEY = os.getenv('MCP_SECRET_KEY', 'your-secret-key-change-this')
ALLOWED_HOSTS = os.getenv('MCP_ALLOWED_HOSTS', '*').split(',')
EOF
```

### 3. Systemd 服务配置

```bash
# 创建systemd服务文件
sudo tee /etc/systemd/system/mcp-server.service << 'EOF'
[Unit]
Description=MCP Server
After=network.target

[Service]
Type=exec
User=mcpuser
Group=mcpuser
WorkingDirectory=/opt/mcp
Environment=PATH=/opt/mcp/venv/bin
ExecStart=/opt/mcp/venv/bin/python mcpservice1/server_simple.py
ExecReload=/bin/kill -HUP $MAINPID
Restart=on-failure
RestartSec=5

# 安全设置
NoNewPrivileges=yes
PrivateTmp=yes
ProtectSystem=strict
ProtectHome=yes
ReadWritePaths=/opt/mcp

[Install]
WantedBy=multi-user.target
EOF

# 启用并启动服务
sudo systemctl daemon-reload
sudo systemctl enable mcp-server
sudo systemctl start mcp-server
sudo systemctl status mcp-server
```

### 4. Nginx反向代理配置

```bash
# 创建Nginx配置
sudo tee /etc/nginx/sites-available/mcp << 'EOF'
upstream mcp_backend {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name your-domain.com;  # 替换为你的域名

    # SSL配置（推荐使用Let's Encrypt）
    # listen 443 ssl;
    # ssl_certificate /path/to/ssl/cert.pem;
    # ssl_certificate_key /path/to/ssl/key.pem;

    location / {
        proxy_pass http://mcp_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # SSE支持
        proxy_buffering off;
        proxy_cache off;
        proxy_set_header Connection '';
        proxy_http_version 1.1;
        chunked_transfer_encoding off;
    }

    # 健康检查端点
    location /health {
        proxy_pass http://mcp_backend/health;
        access_log off;
    }

    # 静态文件（如果有）
    location /static/ {
        alias /opt/mcp/static/;
        expires 30d;
    }
}
EOF

# 启用站点
sudo ln -s /etc/nginx/sites-available/mcp /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## Docker容器部署

### 1. 创建Dockerfile

```dockerfile
# Dockerfile
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 创建非root用户
RUN adduser --disabled-password --gecos '' mcpuser && \
    chown -R mcpuser:mcpuser /app
USER mcpuser

# 暴露端口
EXPOSE 8000

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# 启动命令
CMD ["python", "mcpservice1/server_simple.py"]
```

### 2. 创建docker-compose.yml

```yaml
# docker-compose.yml
version: '3.8'

services:
  mcp-server:
    build: .
    ports:
      - "8000:8000"
    environment:
      - MCP_HOST=0.0.0.0
      - MCP_PORT=8000
      - MCP_LOG_LEVEL=info
    volumes:
      - ./logs:/app/logs
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 5s

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - mcp-server
    restart: unless-stopped

volumes:
  logs:
```

### 3. 构建和运行

```bash
# 构建镜像
docker build -t mcp-server:latest .

# 使用docker-compose运行
docker-compose up -d

# 查看日志
docker-compose logs -f mcp-server

# 扩展服务（多实例）
docker-compose up -d --scale mcp-server=3
```

## 云服务部署

### AWS EC2 部署

```bash
# 1. 创建EC2实例（Ubuntu 20.04 LTS）
# 2. 配置安全组：开放80, 443, 8000端口

# 3. 连接到实例并部署
ssh -i your-key.pem ubuntu@your-ec2-ip

# 安装Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker ubuntu

# 部署应用
git clone <your-repo>
cd mcp
docker-compose up -d
```

### Google Cloud Platform 部署

```bash
# 使用Cloud Run部署
gcloud run deploy mcp-server \
    --image gcr.io/PROJECT-ID/mcp-server \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --port 8000
```

### Azure Container Instances

```bash
# 创建容器组
az container create \
    --resource-group myResourceGroup \
    --name mcp-server \
    --image your-registry/mcp-server:latest \
    --ports 8000 \
    --ip-address public \
    --location eastus
```

## 负载均衡和高可用

### 1. 多实例部署

```yaml
# docker-compose.yml - 高可用配置
version: '3.8'

services:
  mcp-server:
    build: .
    deploy:
      replicas: 3
      restart_policy:
        condition: on-failure
        delay: 5s
        max_attempts: 3
    environment:
      - MCP_HOST=0.0.0.0
      - MCP_PORT=8000
    networks:
      - mcp-network

  nginx-lb:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx-lb.conf:/etc/nginx/nginx.conf:ro
    depends_on:
      - mcp-server
    networks:
      - mcp-network

networks:
  mcp-network:
    driver: bridge
```

### 2. Nginx负载均衡配置

```nginx
# nginx-lb.conf
upstream mcp_cluster {
    least_conn;
    server mcp-server_1:8000 weight=1 max_fails=3 fail_timeout=30s;
    server mcp-server_2:8000 weight=1 max_fails=3 fail_timeout=30s;
    server mcp-server_3:8000 weight=1 max_fails=3 fail_timeout=30s;
}

server {
    listen 80;

    location / {
        proxy_pass http://mcp_cluster;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;

        # 连接超时设置
        proxy_connect_timeout 30s;
        proxy_send_timeout 30s;
        proxy_read_timeout 30s;

        # 重试设置
        proxy_next_upstream error timeout invalid_header http_500 http_502 http_503;
        proxy_next_upstream_tries 3;
        proxy_next_upstream_timeout 30s;
    }
}
```

## 监控和日志

### 1. 应用监控

```python
# 在server_simple.py中添加监控端点
from datetime import datetime
import psutil

@app.get("/metrics")
async def metrics():
    """监控指标端点"""
    return {
        "timestamp": datetime.now().isoformat(),
        "uptime": time.time() - start_time,
        "memory_usage": psutil.virtual_memory().percent,
        "cpu_usage": psutil.cpu_percent(),
        "active_connections": len(message_store),
        "total_requests": request_counter,
        "health": "healthy"
    }
```

### 2. 日志配置

```python
# logging_config.py
import logging
import logging.handlers
import os

def setup_logging():
    """配置日志"""
    log_level = os.getenv('LOG_LEVEL', 'INFO').upper()
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

    # 控制台日志
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter(log_format))

    # 文件日志（轮转）
    file_handler = logging.handlers.RotatingFileHandler(
        'logs/mcp-server.log',
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    file_handler.setFormatter(logging.Formatter(log_format))

    # 配置根日志记录器
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
```

### 3. 健康检查脚本

```bash
#!/bin/bash
# health_check.sh
set -e

HOST=${MCP_HOST:-localhost}
PORT=${MCP_PORT:-8000}
TIMEOUT=${HEALTH_TIMEOUT:-10}

# 检查HTTP健康端点
HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" \
    --max-time $TIMEOUT "http://$HOST:$PORT/health" || echo "000")

if [ "$HTTP_STATUS" = "200" ]; then
    echo "✓ HTTP health check passed"
    exit 0
else
    echo "✗ HTTP health check failed (status: $HTTP_STATUS)"
    exit 1
fi
```

### 4. 自动化部署脚本

```bash
#!/bin/bash
# deploy.sh
set -e

echo "🚀 开始部署MCP服务器..."

# 检查依赖
command -v docker >/dev/null 2>&1 || { echo "需要安装Docker"; exit 1; }
command -v docker-compose >/dev/null 2>&1 || { echo "需要安装docker-compose"; exit 1; }

# 拉取最新代码
git pull origin main

# 构建和部署
docker-compose down
docker-compose build --no-cache
docker-compose up -d

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 10

# 健康检查
if curl -f http://localhost:8000/health; then
    echo "✅ 部署成功！服务运行正常"
else
    echo "❌ 部署失败！服务健康检查未通过"
    docker-compose logs
    exit 1
fi

echo "🎉 部署完成！"
echo "📊 服务状态: http://localhost:8000/health"
echo "📖 API文档: http://localhost:8000/api/info"
```

## 故障排除

### 常见问题

1. **端口被占用**
   ```bash
   # 检查端口占用
   lsof -i :8000
   # 或
   netstat -tulpn | grep 8000
   ```

2. **依赖安装失败**
   ```bash
   # 升级pip
   pip install --upgrade pip
   # 使用国内镜像
   pip install -i https://pypi.tuna.tsinghua.edu.cn/simple/ -r requirements.txt
   ```

3. **权限问题**
   ```bash
   # 检查文件权限
   ls -la /opt/mcp
   # 修复权限
   sudo chown -R mcpuser:mcpuser /opt/mcp
   ```

4. **内存不足**
   ```bash
   # 检查内存使用
   free -h
   # 添加swap空间
   sudo fallocate -l 1G /swapfile
   sudo chmod 600 /swapfile
   sudo mkswap /swapfile
   sudo swapon /swapfile
   ```

### 调试模式

```bash
# 启用调试模式
export MCP_LOG_LEVEL=DEBUG
export MCP_DEBUG=1

# 直接运行（非后台）
cd mcpservice1
python server_simple.py
```

这个部署指南涵盖了从开发到生产的完整部署流程，包括容器化、云部署、高可用性和监控等重要方面。