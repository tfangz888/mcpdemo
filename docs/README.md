# MCP Server & Client Demo

本项目演示了一个完整的MCP (Model Context Protocol) 服务器和客户端实现，支持三种不同的通信模式。

## 项目结构

```
mcp/
├── mcpservice1/          # MCP Server
│   └── server.py        # 服务器主文件
├── mcpclient1/          # MCP Client
│   └── client.py        # 客户端主文件
├── docs/                # 文档
│   ├── README.md        # 项目说明
│   ├── API.md           # API文档
│   └── USAGE.md         # 使用说明
├── requirements.txt     # 依赖包列表
└── CLAUDE.md           # Claude Code 配置
```

## 功能特性

### MCP Server (mcpservice1/server.py)

- **标准 MCP 协议**: 基于 FastMCP 的标准实现
- **简单 HTTP API**: REST API 接口用于工具调用
- **Server-Sent Events (SSE)**: 实时数据推送
- **可流式 HTTP**: 支持流式响应的长时间操作

### MCP Client (mcpclient1/client.py)

- **多模式通信**: 支持所有三种通信模式
- **自动化测试**: 包含完整的测试套件
- **交互模式**: 支持手动测试和调试
- **错误处理**: 完善的异常处理和日志记录

## 通信模式

### 1. 标准 MCP 协议
使用 FastMCP 框架的标准协议实现，适用于标准 MCP 客户端。

### 2. 简单 HTTP API
RESTful API 接口，支持同步请求-响应模式。

**端点**: `POST /api/simple`

**请求格式**:
```json
{
  "tool": "tool_name",
  "params": {
    "param1": "value1"
  }
}
```

### 3. Server-Sent Events (SSE)
实时数据推送，客户端可以接收服务器的实时更新。

**端点**: `GET /api/sse`

### 4. 可流式 HTTP
支持长时间操作的流式响应，适用于需要实时反馈的操作。

**端点**: `POST /api/stream`

## 可用工具

1. **add_message**: 添加消息到消息存储
2. **get_messages**: 获取所有消息
3. **clear_messages**: 清空所有消息
4. **echo**: 回显文本

## 安装依赖

```bash
pip install fastmcp fastapi uvicorn httpx sse-starlette
```

## 快速开始

### 1. 启动服务器

```bash
cd mcpservice1
python server.py
```

服务器将在 `http://localhost:8000` 启动。

### 2. 运行客户端测试

**自动化测试**:
```bash
cd mcpclient1
python client.py
```

**交互模式**:
```bash
cd mcpclient1
python client.py --interactive
```

### 3. 可用端点

- **健康检查**: `GET /health`
- **服务器信息**: `GET /api/info`
- **标准 MCP**: `POST /mcp`
- **简单 HTTP**: `POST /api/simple`
- **SSE**: `GET /api/sse`
- **流式 HTTP**: `POST /api/stream`

## 使用示例

详细使用示例请参考 [USAGE.md](USAGE.md)

## API 文档

详细 API 文档请参考 [API.md](API.md)

## 部署指南

完整的部署指南请参考 [DEPLOYMENT.md](DEPLOYMENT.md)，包括：
- 本地开发部署
- 生产环境部署
- Docker容器部署
- 云服务部署
- 负载均衡和高可用
- 监控和日志

## 开发说明

- 基于 Python 3.7+ 开发
- 使用 FastMCP 框架进行 MCP 协议实现
- 使用 FastAPI 提供 HTTP API
- 支持跨域访问 (CORS)
- 包含完整的错误处理和日志记录

## 许可证

MIT License
