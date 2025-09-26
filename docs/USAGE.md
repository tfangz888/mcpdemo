# MCP Server & Client 使用指南

## 环境准备

### 1. 安装 Python 依赖

```bash
pip install fastmcp fastapi uvicorn httpx sse-starlette
```

### 2. 项目结构验证

确保项目目录结构如下：
```
mcp/
├── mcpservice1/server.py
├── mcpclient1/client.py
├── docs/
└── requirements.txt
```

## 服务器启动

### 基本启动

```bash
cd mcpservice1
python server.py
```

服务器将在 `http://localhost:8000` 启动并显示：
```
Starting MCP Server...
Available endpoints:
  - Standard MCP: http://localhost:8000/mcp
  - Simple HTTP: http://localhost:8000/api/simple
  - Server-Sent Events: http://localhost:8000/api/sse
  - Streamable HTTP: http://localhost:8000/api/stream
  - Server Info: http://localhost:8000/api/info
  - Health Check: http://localhost:8000/health
```

### 服务器配置

可以通过修改 `server.py` 中的参数来配置服务器：

```python
# 修改端口和主机
uvicorn.run(app, host="0.0.0.0", port=8080, log_level="info")
```

## 客户端使用

### 1. 自动化测试

运行完整的测试套件：

```bash
cd mcpclient1
python client.py
```

这将执行所有通信模式的测试并输出详细结果。

### 2. 交互模式

启动交互模式进行手动测试：

```bash
cd mcpclient1
python client.py --interactive
```

交互模式命令：

#### 基本命令
```bash
mcp-client> echo Hello World          # 回显文本
mcp-client> add Test message          # 添加消息
mcp-client> get                       # 获取所有消息
mcp-client> clear                     # 清空消息
```

#### 高级命令
```bash
mcp-client> sse 15                    # 监听SSE 15秒
mcp-client> stream echo Hello         # 流式回显
mcp-client> stream add_message Hello  # 流式添加消息
mcp-client> test                      # 运行完整测试
mcp-client> quit                      # 退出
```

## 通信模式详解

### 1. 简单 HTTP API

最基础的请求-响应模式：

```python
import httpx
import asyncio

async def test_simple_http():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/simple",
            json={
                "tool": "echo",
                "params": {"text": "Hello World"}
            }
        )
        result = response.json()
        print(result)

asyncio.run(test_simple_http())
```

### 2. Server-Sent Events (SSE)

实时数据推送：

**Python 客户端**:
```python
import httpx
import json

async def listen_sse():
    async with httpx.AsyncClient() as client:
        async with client.stream('GET', 'http://localhost:8000/api/sse') as response:
            async for line in response.aiter_lines():
                if line.startswith('data: '):
                    data = json.loads(line[6:])
                    print(f"Received: {data}")

asyncio.run(listen_sse())
```

**JavaScript 客户端**:
```javascript
const eventSource = new EventSource('http://localhost:8000/api/sse');

eventSource.onmessage = function(event) {
    const data = JSON.parse(event.data);
    console.log('Received:', data);
};

// 关闭连接
eventSource.close();
```

### 3. 可流式 HTTP

长时间操作的流式响应：

```python
async def test_streaming():
    async with httpx.AsyncClient() as client:
        async with client.stream(
            'POST',
            'http://localhost:8000/api/stream',
            json={"tool": "add_message", "params": {"content": "Streaming test"}}
        ) as response:
            async for chunk in response.aiter_lines():
                if chunk:
                    data = json.loads(chunk)
                    print(f"Stream chunk: {data}")

asyncio.run(test_streaming())
```

## 实际应用场景

### 1. 简单工具调用

适用于快速的工具调用和数据查询：

```python
# 添加数据
await client.post("/api/simple", json={
    "tool": "add_message",
    "params": {"content": "用户输入的数据"}
})

# 查询数据
response = await client.post("/api/simple", json={
    "tool": "get_messages",
    "params": {}
})
```

### 2. 实时监控

使用 SSE 进行实时状态监控：

```python
# 监控服务器状态和消息更新
async with client.stream('GET', '/api/sse') as response:
    async for line in response.aiter_lines():
        if 'heartbeat' in line:
            # 处理心跳信息
            pass
        elif 'latest_message' in line:
            # 处理新消息通知
            pass
```

### 3. 长时间任务

使用流式 HTTP 处理长时间运行的任务：

```python
# 执行长时间任务并获取实时进度
async with client.stream('POST', '/api/stream', json={
    "tool": "complex_task",
    "params": {"data": "large_dataset"}
}) as response:
    async for chunk in response.aiter_lines():
        data = json.loads(chunk)
        if data['type'] == 'processing':
            print(f"进度: {data['message']}")
        elif data['type'] == 'result':
            print(f"结果: {data['data']}")
```

## 故障排除

### 常见问题

1. **连接拒绝错误**
   - 确保服务器已启动
   - 检查端口是否正确 (默认 8000)
   - 验证防火墙设置

2. **依赖包缺失**
   ```bash
   pip install -r requirements.txt
   ```

3. **权限错误**
   ```bash
   # 如果遇到权限问题，使用用户安装
   pip install --user fastmcp fastapi uvicorn httpx sse-starlette
   ```

4. **端口被占用**
   ```bash
   # 查找占用端口的进程
   lsof -i :8000
   # 或者修改服务器端口
   uvicorn.run(app, host="0.0.0.0", port=8001)
   ```

### 调试技巧

1. **启用详细日志**
   ```python
   import logging
   logging.basicConfig(level=logging.DEBUG)
   ```

2. **使用 curl 测试**
   ```bash
   # 测试健康检查
   curl http://localhost:8000/health

   # 测试简单 API
   curl -X POST http://localhost:8000/api/simple \
     -H "Content-Type: application/json" \
     -d '{"tool": "echo", "params": {"text": "test"}}'
   ```

3. **检查服务器日志**
   服务器会输出详细的请求和响应日志，有助于调试问题。

## 扩展开发

### 添加新工具

在 `server.py` 中添加新的工具函数：

```python
@mcp.tool()
def my_new_tool(param1: str, param2: int) -> Dict[str, Any]:
    """自定义工具描述"""
    # 工具逻辑
    result = {"param1": param1, "param2": param2 * 2}
    return {"success": True, "result": result}
```

### 自定义端点

添加新的 HTTP 端点：

```python
@app.post("/api/custom")
async def custom_endpoint(request: Request):
    body = await request.json()
    # 自定义逻辑
    return {"message": "Custom response"}
```

### 客户端扩展

扩展客户端功能：

```python
class ExtendedMCPClient(MCPClient):
    async def my_custom_method(self):
        # 自定义客户端方法
        return await self.test_simple_http("my_new_tool", {"param1": "value", "param2": 42})
```

这样您就可以根据具体需求扩展和定制 MCP 服务器和客户端的功能。