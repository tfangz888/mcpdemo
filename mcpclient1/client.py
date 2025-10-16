#!/usr/bin/env python3
"""
MCP Client with support for HTTP, SSE, and Streamable HTTP communication modes
"""

import asyncio
import json
import logging
import sys
import argparse
from typing import Dict, Any, Optional
from datetime import datetime

import httpx
from fastmcp import FastMCP

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MCPClient:
    def __init__(self, server_url: str = "http://localhost:8000", api_key: str = None, application: str = None, instance: str = None):
        self.server_url = server_url
        headers = {
            "x-windmcp-apiKey": api_key,
            "x-windmcp-application": application,
            "x-windmcp-instance": instance,
        }
        self.client = httpx.AsyncClient(timeout=30.0, headers=headers)

    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()

    async def test_standard_mcp(self) -> Dict[str, Any]:
        """Test standard MCP protocol communication"""
        try:
            # For standard MCP, we would typically use the FastMCP client
            # This is a simplified example
            response = await self.client.get(f"{self.server_url}/api/info")
            response.raise_for_status()
            result = response.json()

            logger.info("Standard MCP communication test successful")
            return {"success": True, "mode": "Standard MCP", "data": result}
        except Exception as e:
            logger.error(f"Standard MCP test failed: {e}")
            return {"success": False, "mode": "Standard MCP", "error": str(e)}

    async def test_simple_http(self, tool: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Test simple HTTP communication"""
        try:
            payload = {"tool": tool, "params": params}
            response = await self.client.post(f"{self.server_url}/api/simple", json=payload)
            response.raise_for_status()
            result = response.json()

            logger.info(f"Simple HTTP communication test successful: {tool}")
            return {"success": True, "mode": "Simple HTTP", "data": result}
        except Exception as e:
            logger.error(f"Simple HTTP test failed: {e}")
            return {"success": False, "mode": "Simple HTTP", "error": str(e)}

    async def test_sse_communication(self, duration: int = 10) -> Dict[str, Any]:
        """Test Server-Sent Events communication"""
        try:
            messages = []
            async with self.client.stream('GET', f"{self.server_url}/api/sse") as response:
                response.raise_for_status()

                logger.info("Starting SSE communication test...")
                start_time = asyncio.get_event_loop().time()

                async for line in response.aiter_lines():
                    if asyncio.get_event_loop().time() - start_time > duration:
                        break

                    if line.startswith('data: '):
                        try:
                            data = json.loads(line[6:])  # Remove 'data: ' prefix
                            messages.append(data)
                            logger.info(f"Received SSE message: {data.get('type', 'unknown')}")
                        except json.JSONDecodeError:
                            continue

            logger.info(f"SSE communication test completed, received {len(messages)} messages")
            return {"success": True, "mode": "Server-Sent Events", "messages_received": len(messages), "messages": messages[:5]}  # Return first 5 messages
        except Exception as e:
            logger.error(f"SSE test failed: {e}")
            return {"success": False, "mode": "Server-Sent Events", "error": str(e)}

    async def test_streamable_http(self, tool: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Test streamable HTTP communication"""
        try:
            payload = {"tool": tool, "params": params}
            chunks = []

            async with self.client.stream('POST', f"{self.server_url}/api/stream", json=payload) as response:
                response.raise_for_status()

                logger.info(f"Starting streamable HTTP test: {tool}")
                async for chunk in response.aiter_lines():
                    if chunk:
                        try:
                            data = json.loads(chunk)
                            chunks.append(data)
                            logger.info(f"Received stream chunk: {data.get('type', 'unknown')}")
                        except json.JSONDecodeError:
                            continue

            logger.info(f"Streamable HTTP test completed, received {len(chunks)} chunks")
            return {"success": True, "mode": "Streamable HTTP", "chunks_received": len(chunks), "chunks": chunks}
        except Exception as e:
            logger.error(f"Streamable HTTP test failed: {e}")
            return {"success": False, "mode": "Streamable HTTP", "error": str(e)}

    async def run_comprehensive_test(self):
        """Run comprehensive tests for all communication modes"""
        print("=" * 60)
        print("MCP Client - Comprehensive Communication Test")
        print("=" * 60)

        results = []

        # Test 1: Standard MCP
        print("\n1. Testing Standard MCP...")
        result1 = await self.test_standard_mcp()
        results.append(result1)
        print(f"   Result: {'✓ PASS' if result1['success'] else '✗ FAIL'}")
        if not result1['success']:
            print(f"   Error: {result1.get('error', 'Unknown error')}")

        # Test 2: Simple HTTP
        print("\n2. Testing Simple HTTP...")
        result2 = await self.test_simple_http("echo", {"text": "Hello from Simple HTTP!"})
        results.append(result2)
        print(f"   Result: {'✓ PASS' if result2['success'] else '✗ FAIL'}")
        if result2['success'] and result2.get('data'):
            echo_result = result2['data'].get('result', {}).get('echo', 'No echo received')
            print(f"   Echo: {echo_result}")

        # Test 3: Add a message via Simple HTTP
        print("\n3. Adding message via Simple HTTP...")
        result3 = await self.test_simple_http("add_message", {"content": "Test message from client"})
        results.append(result3)
        print(f"   Result: {'✓ PASS' if result3['success'] else '✗ FAIL'}")

        # Test 4: Get messages via Simple HTTP
        print("\n4. Getting messages via Simple HTTP...")
        result4 = await self.test_simple_http("get_messages", {})
        results.append(result4)
        print(f"   Result: {'✓ PASS' if result4['success'] else '✗ FAIL'}")
        if result4['success'] and result4.get('data'):
            message_count = result4['data'].get('result', {}).get('count', 0)
            print(f"   Message count: {message_count}")

        # Test 5: Server-Sent Events
        print("\n5. Testing Server-Sent Events (10 seconds)...")
        result5 = await self.test_sse_communication(duration=10)
        results.append(result5)
        print(f"   Result: {'✓ PASS' if result5['success'] else '✗ FAIL'}")
        if result5['success']:
            print(f"   Messages received: {result5.get('messages_received', 0)}")

        # Test 6: Streamable HTTP
        print("\n6. Testing Streamable HTTP...")
        result6 = await self.test_streamable_http("add_message", {"content": "Streamed message"})
        results.append(result6)
        print(f"   Result: {'✓ PASS' if result6['success'] else '✗ FAIL'}")
        if result6['success']:
            print(f"   Stream chunks received: {result6.get('chunks_received', 0)}")

        # Test 7: Streamable HTTP with get_messages
        print("\n7. Testing Streamable HTTP (get messages)...")
        result7 = await self.test_streamable_http("get_messages", {})
        results.append(result7)
        print(f"   Result: {'✓ PASS' if result7['success'] else '✗ FAIL'}")

        # Summary
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)

        passed = sum(1 for r in results if r['success'])
        total = len(results)

        print(f"Total tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success rate: {(passed/total)*100:.1f}%")

        if passed == total:
            print("🎉 All tests passed!")
        else:
            print("⚠️  Some tests failed. Check the logs above for details.")

        return results

    async def interactive_mode(self):
        """Interactive mode for manual testing"""
        print("=" * 60)
        print("MCP Client - Interactive Mode")
        print("=" * 60)
        print("Available commands:")
        print("  1. echo <text>           - Echo text via Simple HTTP")
        print("  2. add <message>         - Add message via Simple HTTP")
        print("  3. get                   - Get all messages via Simple HTTP")
        print("  4. clear                 - Clear all messages via Simple HTTP")
        print("  5. sse <duration>        - Listen to SSE for specified seconds")
        print("  6. stream <tool> <text>  - Test streamable HTTP")
        print("  7. test                  - Run comprehensive test")
        print("  8. quit                  - Exit interactive mode")
        print()

        while True:
            try:
                command = input("mcp-client> ").strip().split()
                if not command:
                    continue

                cmd = command[0].lower()

                if cmd == "quit":
                    break
                elif cmd == "echo":
                    text = " ".join(command[1:]) if len(command) > 1 else "Hello World"
                    result = await self.test_simple_http("echo", {"text": text})
                    print(f"Result: {result}")
                elif cmd == "add":
                    message = " ".join(command[1:]) if len(command) > 1 else "Default message"
                    result = await self.test_simple_http("add_message", {"content": message})
                    print(f"Result: {result}")
                elif cmd == "get":
                    result = await self.test_simple_http("get_messages", {})
                    print(f"Result: {result}")
                elif cmd == "clear":
                    result = await self.test_simple_http("clear_messages", {})
                    print(f"Result: {result}")
                elif cmd == "sse":
                    duration = int(command[1]) if len(command) > 1 and command[1].isdigit() else 5
                    result = await self.test_sse_communication(duration)
                    print(f"Result: {result}")
                elif cmd == "stream":
                    tool = command[1] if len(command) > 1 else "echo"
                    text = " ".join(command[2:]) if len(command) > 2 else "Stream test"
                    params = {"text": text} if tool == "echo" else {"content": text}
                    result = await self.test_streamable_http(tool, params)
                    print(f"Result: {result}")
                elif cmd == "test":
                    await self.run_comprehensive_test()
                else:
                    print(f"Unknown command: {cmd}")

            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
            except Exception as e:
                print(f"Error: {e}")

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="MCP Client with support for HTTP, SSE, and Streamable HTTP communication modes",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python client.py                                    # Connect to localhost:8000, run tests
  python client.py --interactive                      # Connect to localhost:8000, interactive mode
  python client.py --server http://192.168.1.100:8000  # Connect to remote server
  python client.py --server http://10.0.0.5:8000 --interactive  # Remote server, interactive mode
        """
    )

    parser.add_argument(
        '--server', '-s',
        type=str,
        default='http://localhost:8000',
        help='MCP Server URL (default: http://localhost:8000)'
    )

    parser.add_argument(
        '--interactive', '-i',
        action='store_true',
        help='Run in interactive mode for manual testing'
    )

    parser.add_argument('--api-key', type=str, required=True, help='API Key for x-windmcp-apiKey header')
    parser.add_argument('--application', type=str, required=True, help='Application name for x-windmcp-application header')
    parser.add_argument('--instance', type=str, required=True, help='Instance ID for x-windmcp-instance header')

    return parser.parse_args()

async def main():
    """Main function"""
    args = parse_arguments()

    print("MCP Client starting...")
    print(f"Server URL: {args.server}")
    print("Make sure the MCP Server is running before testing.")
    print()

    client = MCPClient(
        server_url=args.server,
        api_key=args.api_key,
        application=args.application,
        instance=args.instance
    )

    try:
        if args.interactive:
            await client.interactive_mode()
        else:
            await client.run_comprehensive_test()
    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(main())