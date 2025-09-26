#!/usr/bin/env python3
"""
MCP Server with support for HTTP, SSE, and Streamable HTTP communication modes
"""

import asyncio
import json
import logging
import sys
from typing import Dict, Any, List, Optional
from datetime import datetime

from fastmcp import FastMCP
from fastapi import FastAPI, Request, Response
from fastapi.responses import StreamingResponse, JSONResponse
from sse_starlette.sse import EventSourceResponse
import uvicorn

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastMCP
mcp = FastMCP("Demo MCP Server")

# Storage for demonstration
message_store: List[Dict[str, Any]] = []

# Internal functions for direct calling
def _add_message(content: str) -> Dict[str, Any]:
    """Add a message to the message store"""
    message = {
        "id": len(message_store) + 1,
        "content": content,
        "timestamp": datetime.now().isoformat(),
        "type": "message"
    }
    message_store.append(message)
    logger.info(f"Added message: {message}")
    return {"success": True, "message": message}

def _get_messages() -> Dict[str, Any]:
    """Get all messages from the store"""
    return {"messages": message_store, "count": len(message_store)}

def _clear_messages() -> Dict[str, Any]:
    """Clear all messages from the store"""
    global message_store
    count = len(message_store)
    message_store.clear()
    return {"success": True, "cleared_count": count}

def _echo(text: str) -> Dict[str, Any]:
    """Echo back the provided text"""
    return {"echo": text, "timestamp": datetime.now().isoformat()}

# MCP tool wrappers
@mcp.tool()
def add_message(content: str) -> Dict[str, Any]:
    """Add a message to the message store"""
    return _add_message(content)

@mcp.tool()
def get_messages() -> Dict[str, Any]:
    """Get all messages from the store"""
    return _get_messages()

@mcp.tool()
def clear_messages() -> Dict[str, Any]:
    """Clear all messages from the store"""
    return _clear_messages()

@mcp.tool()
def echo(text: str) -> Dict[str, Any]:
    """Echo back the provided text"""
    return _echo(text)

# Use mcp.run() directly instead of accessing the app
# We'll add custom routes using @mcp.custom_route decorator instead

# Additional HTTP endpoints for different communication modes

@mcp.custom_route("/health", methods=["GET"])
async def health_check(request: Request):
    """Health check endpoint"""
    return JSONResponse({"status": "healthy", "timestamp": datetime.now().isoformat()})

@mcp.custom_route("/api/simple", methods=["POST"])
async def simple_http_endpoint(request: Request):
    """Simple HTTP endpoint for basic communication"""
    try:
        body = await request.json()
        tool_name = body.get("tool", "echo")
        params = body.get("params", {})

        # Execute the tool
        if tool_name == "add_message":
            result = _add_message(params.get("content", ""))
        elif tool_name == "get_messages":
            result = _get_messages()
        elif tool_name == "clear_messages":
            result = _clear_messages()
        elif tool_name == "echo":
            result = _echo(params.get("text", ""))
        else:
            result = {"error": f"Unknown tool: {tool_name}"}

        return JSONResponse({"result": result, "timestamp": datetime.now().isoformat()})
    except Exception as e:
        logger.error(f"Error in simple HTTP endpoint: {e}")
        return JSONResponse({"error": str(e)}, status_code=500)

@mcp.custom_route("/api/sse", methods=["GET"])
async def server_sent_events(request: Request):
    """Server-Sent Events endpoint for real-time communication"""
    async def event_generator():
        counter = 0
        while True:
            # Send periodic updates
            counter += 1
            data = {
                "type": "heartbeat",
                "counter": counter,
                "timestamp": datetime.now().isoformat(),
                "message_count": len(message_store)
            }
            yield {"data": json.dumps(data)}

            # Send latest message if available
            if message_store:
                latest_message = message_store[-1]
                yield {"data": json.dumps({
                    "type": "latest_message",
                    "message": latest_message
                })}

            await asyncio.sleep(2)  # Send updates every 2 seconds

    return EventSourceResponse(event_generator())

@mcp.custom_route("/api/stream", methods=["POST"])
async def streamable_http_endpoint(request: Request):
    """Streamable HTTP endpoint for streaming responses"""
    try:
        body = await request.json()
        tool_name = body.get("tool", "echo")
        params = body.get("params", {})

        async def response_generator():
            # Send initial response
            yield json.dumps({
                "type": "start",
                "tool": tool_name,
                "timestamp": datetime.now().isoformat()
            }) + "\n"

            await asyncio.sleep(0.5)  # Simulate processing delay

            # Execute the tool and stream the response
            if tool_name == "add_message":
                content = params.get("content", "")
                yield json.dumps({
                    "type": "processing",
                    "message": f"Adding message: {content}"
                }) + "\n"
                await asyncio.sleep(0.5)

                result = _add_message(content)
                yield json.dumps({
                    "type": "result",
                    "data": result
                }) + "\n"

            elif tool_name == "get_messages":
                yield json.dumps({
                    "type": "processing",
                    "message": "Retrieving messages..."
                }) + "\n"
                await asyncio.sleep(0.3)

                result = _get_messages()
                yield json.dumps({
                    "type": "result",
                    "data": result
                }) + "\n"

            elif tool_name == "echo":
                text = params.get("text", "")
                yield json.dumps({
                    "type": "processing",
                    "message": f"Echoing: {text}"
                }) + "\n"
                await asyncio.sleep(0.3)

                result = _echo(text)
                yield json.dumps({
                    "type": "result",
                    "data": result
                }) + "\n"

            # Send completion
            yield json.dumps({
                "type": "complete",
                "timestamp": datetime.now().isoformat()
            }) + "\n"

        from fastapi.responses import StreamingResponse
        return StreamingResponse(
            response_generator(),
            media_type="application/x-ndjson",
            headers={"Cache-Control": "no-cache"}
        )

    except Exception as e:
        logger.error(f"Error in streamable HTTP endpoint: {e}")
        return JSONResponse({"error": str(e)}, status_code=500)

@mcp.custom_route("/api/info", methods=["GET"])
async def server_info(request: Request):
    """Get server information and available endpoints"""
    return JSONResponse({
        "server": "MCP Demo Server",
        "version": "1.0.0",
        "communication_modes": [
            {
                "name": "Standard MCP",
                "endpoint": "/mcp",
                "description": "Standard MCP protocol communication"
            },
            {
                "name": "Simple HTTP",
                "endpoint": "/api/simple",
                "method": "POST",
                "description": "Simple HTTP API for tool execution"
            },
            {
                "name": "Server-Sent Events",
                "endpoint": "/api/sse",
                "method": "GET",
                "description": "Real-time updates via Server-Sent Events"
            },
            {
                "name": "Streamable HTTP",
                "endpoint": "/api/stream",
                "method": "POST",
                "description": "Streaming HTTP responses for long-running operations"
            }
        ],
        "tools": [
            {"name": "add_message", "description": "Add a message to the store"},
            {"name": "get_messages", "description": "Get all messages"},
            {"name": "clear_messages", "description": "Clear all messages"},
            {"name": "echo", "description": "Echo back text"}
        ],
        "message_count": len(message_store)
    })

if __name__ == "__main__":
    print("Starting MCP Server...")
    print("Available endpoints:")
    print("  - Standard MCP: http://localhost:8000/mcp")
    print("  - Simple HTTP: http://localhost:8000/api/simple")
    print("  - Server-Sent Events: http://localhost:8000/api/sse")
    print("  - Streamable HTTP: http://localhost:8000/api/stream")
    print("  - Server Info: http://localhost:8000/api/info")
    print("  - Health Check: http://localhost:8000/health")

    # Run the FastMCP server in HTTP mode
    import uvicorn
    uvicorn.run(mcp.http_app, host="0.0.0.0", port=8000, log_level="info")