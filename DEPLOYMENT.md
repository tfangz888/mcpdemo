# MCP 应用打包部署文档

## 打包结果总览

已成功使用 PyInstaller 将 Python 应用打包为可执行文件：

### 可执行文件
```
dist/
├── mcpservice1          (27M) - 完整MCP服务器 (server.py)
├── mcpservice_simple1   (24M) - 简化MCP服务器 (server_simple.py)
└── mcpclient1           (27M) - MCP客户端 (client.py)
```

### 目录分发版本
```
dist/
├── mcpservice1_dist/    (69M) - 完整MCP服务器目录版
├── mcpservice_simple1_dist/ (62M) - 简化MCP服务器目录版
└── mcpclient1_dist/     (69M) - MCP客户端目录版
```

## 测试结果

### ✅ 正常工作
- **mcpservice_simple1**: 可正常启动，适用于opensuse15
- **mcpservice1**: 可正常启动，适用于opensuse15

### ⚠️ 需要修复
- **mcpclient1**: 缺少 fastmcp 和 httpx 依赖包

## 使用方法

### 启动服务器

#### 简化版服务器 (推荐)
```bash
./dist/mcpservice_simple1
```

#### 完整版服务器
```bash
./dist/mcpservice1
```

#### 可用端点
- Simple HTTP: http://localhost:8000/api/simple
- Server-Sent Events: http://localhost:8000/api/sse
- Streamable HTTP: http://localhost:8000/api/stream
- Server Info: http://localhost:8000/api/info
- Health Check: http://localhost:8000/health

### 客户端使用
```bash
# 目前需要先安装依赖
pip install fastmcp httpx

# 然后运行
./dist/mcpclient1 --help
./dist/mcpclient1 --interactive
./dist/mcpclient1 --server http://remote-host:8000
```

## 部署到 openSUSE 15

### 系统要求
- openSUSE Leap 15.x
- 64位 x86_64 架构
- GLIBC 2.39+ (通常已满足)

### 部署步骤

1. **复制文件到目标系统**
```bash
# 复制单个可执行文件
scp dist/mcpservice_simple1 user@opensuse15:/opt/mcp/
scp dist/mcpservice1 user@opensuse15:/opt/mcp/

# 或复制目录版本（包含所有依赖）
scp -r dist/mcpservice_simple1_dist/ user@opensuse15:/opt/mcp/
```

2. **设置权限**
```bash
chmod +x /opt/mcp/mcpservice_simple1
chmod +x /opt/mcp/mcpservice1
```

3. **创建系统服务 (可选)**
```bash
# 创建systemd服务文件
sudo tee /etc/systemd/system/mcp-server.service << EOF
[Unit]
Description=MCP Server
After=network.target

[Service]
Type=simple
User=mcp
WorkingDirectory=/opt/mcp
ExecStart=/opt/mcp/mcpservice_simple1
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# 启用并启动服务
sudo systemctl enable mcp-server
sudo systemctl start mcp-server
```

## 技术细节

### 打包配置
- **工具**: PyInstaller 6.16.0
- **模式**: 单文件可执行 + 目录分发
- **优化**: UPX 压缩已启用
- **依赖**: 所有Python依赖已内嵌

### 包含的依赖
- FastAPI, Uvicorn
- SSE-Starlette
- Pydantic
- HTTPX, Anyio
- 所有系统动态库

### 已知问题
1. mcpclient1 需要手动安装 fastmcp 和 httpx
2. 首次启动可能较慢（解压内嵌依赖）

## 故障排除

### 端口占用
```bash
# 检查端口占用
sudo netstat -tulpn | grep :8000

# 杀死占用进程
sudo lsof -ti:8000 | xargs kill -9
```

### 权限问题
```bash
# 确保可执行权限
chmod +x dist/mcpservice*

# 检查SELinux/AppArmor限制
sudo setsebool -P httpd_can_network_connect 1
```

### 依赖问题
如果运行时出现库依赖错误，使用目录版本：
```bash
cd dist/mcpservice_simple1_dist/
./mcpservice_simple1
```

---
生成时间: $(date)
Python版本: 3.12.3
PyInstaller版本: 6.16.0