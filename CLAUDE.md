# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a MCP (Model Context Protocol) Server and Client demonstration project written in Python using the FastMCP framework. The project showcases three different communication modes: HTTP, Server-Sent Events (SSE), and Streamable HTTP.

## Project Structure

```
mcp/
├── mcpservice1/         # MCP Server implementation
│   ├── server.py       # Main server with FastMCP, FastAPI, SSE support
│   └── __init__.py
├── mcpclient1/         # MCP Client implementation
│   ├── client.py       # Multi-mode client with testing capabilities
│   └── __init__.py
├── docs/               # Documentation
│   ├── README.md       # Project overview
│   ├── API.md          # API documentation
│   └── USAGE.md        # Usage instructions
├── requirements.txt    # Python dependencies
└── test_setup.py      # Setup verification script
```

## Development Commands

### Install Dependencies
```bash
pip install fastmcp fastapi uvicorn httpx sse-starlette
```

### Test Setup
```bash
python test_setup.py
```

### Start MCP Server
```bash
cd mcpservice1
python server.py
```
Server runs on http://localhost:8000

### Run MCP Client Tests
```bash
cd mcpclient1
python client.py                                           # Run automated tests (localhost:8000)
python client.py --interactive                             # Interactive mode (localhost:8000)
python client.py --server http://192.168.1.100:8000       # Connect to remote server
python client.py --server http://10.0.0.5:8000 --interactive  # Remote server, interactive mode
python client.py --help                                    # Show all available options
```

### Available Endpoints
- Standard MCP: `POST /mcp`
- Simple HTTP: `POST /api/simple`
- Server-Sent Events: `GET /api/sse`
- Streamable HTTP: `POST /api/stream`
- Health Check: `GET /health`
- Server Info: `GET /api/info`

## Architecture

### MCP Server (mcpservice1/server.py)
- **FastMCP Integration**: Uses FastMCP framework for standard MCP protocol
- **FastAPI Framework**: Provides HTTP API endpoints
- **Multiple Communication Modes**:
  - Standard MCP protocol via FastMCP
  - Simple HTTP API for synchronous operations
  - Server-Sent Events for real-time updates
  - Streamable HTTP for long-running operations with progress feedback
- **CORS Support**: Cross-origin requests enabled
- **Tools Available**: add_message, get_messages, clear_messages, echo

### MCP Client (mcpclient1/client.py)
- **Multi-Mode Support**: Can communicate via all server communication modes
- **Configurable Server**: Supports connecting to remote servers via --server parameter
- **Automated Testing**: Comprehensive test suite for all communication modes
- **Interactive Mode**: Manual testing and debugging capabilities
- **Async/Await**: Full asynchronous implementation using httpx
- **Error Handling**: Robust error handling and logging
- **Command Line Interface**: Full argument parsing with help text and examples

### Communication Modes

1. **Standard MCP**: Traditional MCP protocol using FastMCP framework
2. **Simple HTTP**: RESTful API for basic request-response operations
3. **Server-Sent Events (SSE)**: Real-time data streaming from server to client
4. **Streamable HTTP**: Progressive responses for long-running operations

## Dependencies

- **fastmcp**: MCP protocol framework
- **fastapi**: Modern web framework for APIs
- **uvicorn**: ASGI server for FastAPI
- **httpx**: Async HTTP client
- **sse-starlette**: Server-Sent Events support

## Testing

The client includes comprehensive tests for all communication modes and provides both automated and interactive testing capabilities. See docs/USAGE.md for detailed testing instructions.