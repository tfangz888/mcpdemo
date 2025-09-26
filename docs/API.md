# MCP Server API 文档

## 概述

MCP Server 提供多种通信接口，支持不同的使用场景和通信模式。

## 端点列表

### 健康检查

#### `GET /health`

检查服务器状态。

**响应**:
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T12:00:00"
}
```

### 服务器信息

#### `GET /api/info`

获取服务器信息和可用端点。

**响应**:
```json
{
  "server": "MCP Demo Server",
  "version": "1.0.0",
  "communication_modes": [...],
  "tools": [...],
  "message_count": 0
}
```

## 通信模式

### 1. 标准 MCP 协议

#### `POST /mcp`

标准 MCP 协议端点，使用 FastMCP 框架处理。

### 2. 简单 HTTP API

#### `POST /api/simple`

同步 HTTP API 调用工具。

**请求体**:
```json
{
  "tool": "tool_name",
  "params": {
    "param_name": "param_value"
  }
}
```

**响应**:
```json
{
  "result": {
    // 工具执行结果
  },
  "timestamp": "2024-01-01T12:00:00"
}
```

**示例**:

**Echo 工具**:
```bash
curl -X POST http://localhost:8000/api/simple \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "echo",
    "params": {"text": "Hello World"}
  }'
```

**添加消息**:
```bash
curl -X POST http://localhost:8000/api/simple \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "add_message",
    "params": {"content": "My message"}
  }'
```

### 3. Server-Sent Events (SSE)

#### `GET /api/sse`

实时数据流，持续推送服务器更新。

**响应格式**: 标准 SSE 格式

**数据类型**:
- `heartbeat`: 心跳消息，包含计数器和消息统计
- `latest_message`: 最新消息更新

**示例数据**:
```
data: {"type": "heartbeat", "counter": 1, "timestamp": "2024-01-01T12:00:00", "message_count": 3}

data: {"type": "latest_message", "message": {"id": 3, "content": "Latest message", "timestamp": "2024-01-01T12:00:00"}}
```

**JavaScript 客户端示例**:
```javascript
const eventSource = new EventSource('http://localhost:8000/api/sse');

eventSource.onmessage = function(event) {
  const data = JSON.parse(event.data);
  console.log('Received:', data);
};
```

### 4. 可流式 HTTP

#### `POST /api/stream`

流式响应，适用于长时间操作，提供实时进度反馈。

**请求体**: 同简单 HTTP API

**响应格式**: NDJSON (换行分隔的 JSON)

**响应阶段**:
1. `start`: 操作开始
2. `processing`: 处理中状态
3. `result`: 最终结果
4. `complete`: 操作完成

**示例响应**:
```
{"type": "start", "tool": "add_message", "timestamp": "2024-01-01T12:00:00"}
{"type": "processing", "message": "Adding message: Hello"}
{"type": "result", "data": {"success": true, "message": {...}}}
{"type": "complete", "timestamp": "2024-01-01T12:00:01"}
```

**Python 客户端示例**:
```python
import httpx
import json

async with httpx.AsyncClient() as client:
    async with client.stream(
        'POST',
        'http://localhost:8000/api/stream',
        json={"tool": "add_message", "params": {"content": "Hello"}}
    ) as response:
        async for line in response.aiter_lines():
            if line:
                data = json.loads(line)
                print(f"Stream: {data}")
```

## 可用工具

### add_message

添加消息到服务器存储。

**参数**:
- `content` (string): 消息内容

**返回**:
```json
{
  "success": true,
  "message": {
    "id": 1,
    "content": "消息内容",
    "timestamp": "2024-01-01T12:00:00",
    "type": "message"
  }
}
```

### get_messages

获取所有存储的消息。

**参数**: 无

**返回**:
```json
{
  "messages": [
    {
      "id": 1,
      "content": "消息内容",
      "timestamp": "2024-01-01T12:00:00",
      "type": "message"
    }
  ],
  "count": 1
}
```

### clear_messages

清空所有存储的消息。

**参数**: 无

**返回**:
```json
{
  "success": true,
  "cleared_count": 5
}
```

### echo

回显提供的文本。

**参数**:
- `text` (string): 要回显的文本

**返回**:
```json
{
  "echo": "回显的文本",
  "timestamp": "2024-01-01T12:00:00"
}
```

## 错误处理

所有端点都包含标准错误处理：

**错误响应格式**:
```json
{
  "error": "错误描述",
  "timestamp": "2024-01-01T12:00:00"
}
```

**常见错误**:
- 400 Bad Request: 请求格式错误
- 404 Not Found: 端点不存在
- 500 Internal Server Error: 服务器内部错误

## CORS 支持

服务器支持跨域请求，允许从任何源访问所有端点。

## 速率限制

当前版本没有实现速率限制，生产环境建议添加适当的速率限制。