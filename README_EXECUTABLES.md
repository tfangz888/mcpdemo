# MCP 独立可执行文件

## 概述

成功将两个Python应用打包成了独立的可执行文件，适用于openSUSE 15系统。这些可执行文件包含所有必要的依赖，无需额外安装Python包即可运行。

## 生成的文件

### 单文件可执行程序（推荐）
- `dist/mcpservice1` (25MB) - MCP服务器可执行文件
- `dist/mcpclient1` (25MB) - MCP客户端可执行文件

### 目录分布式版本
- `dist/mcpservice1_dist/` - 服务器完整分布目录
- `dist/mcpclient1_dist/` - 客户端完整分布目录

## 使用方法

### 启动MCP服务器
```bash
./dist/mcpservice1
```
服务器将在 http://localhost:8000 启动，提供以下端点：
- 标准MCP协议: `POST /mcp`
- 简单HTTP API: `POST /api/simple`
- 服务器信息: `GET /api/info`
- 健康检查: `GET /health`

### 运行MCP客户端

**自动化测试模式：**
```bash
./dist/mcpclient1
```

**交互模式：**
```bash
./dist/mcpclient1 --interactive
```

## 系统要求

- openSUSE 15或兼容的Linux系统
- 不需要安装Python或任何依赖包
- 可执行文件包含所有必要的动态库和依赖

## 部署说明

1. 将 `dist/mcpservice1` 和 `dist/mcpclient1` 文件复制到目标系统
2. 确保文件有执行权限：
   ```bash
   chmod +x mcpservice1 mcpclient1
   ```
3. 直接运行即可，无需额外安装

## 故障排除

如果遇到问题：
1. 检查文件权限是否正确
2. 确保系统是64位Linux
3. 如果需要调试，可以使用目录分布版本：
   ```bash
   ./dist/mcpservice1_dist/mcpservice1
   ./dist/mcpclient1_dist/mcpclient1
   ```

## 包含的依赖

可执行文件包含以下主要依赖：
- FastMCP框架
- FastAPI Web框架
- Uvicorn ASGI服务器
- HTTPX HTTP客户端
- SSE-Starlette (服务器发送事件)
- 所有相关的Python运行时组件