#!/usr/bin/env python3
"""
简单的设置测试脚本
检查基本的 Python 功能是否正常工作
"""

import sys
import json
import asyncio
from datetime import datetime

def test_basic_functionality():
    """测试基本 Python 功能"""
    print("=" * 50)
    print("基本功能测试")
    print("=" * 50)

    # 测试 JSON 序列化
    test_data = {
        "message": "测试消息",
        "timestamp": datetime.now().isoformat(),
        "test": True
    }

    json_str = json.dumps(test_data, ensure_ascii=False)
    parsed_data = json.loads(json_str)

    print(f"✓ JSON 序列化/反序列化: 正常")
    print(f"  原始数据: {test_data}")
    print(f"  解析数据: {parsed_data}")

    # 测试异步功能
    async def async_test():
        await asyncio.sleep(0.1)
        return "异步测试完成"

    result = asyncio.run(async_test())
    print(f"✓ 异步功能: {result}")

    return True

def test_imports():
    """测试必要的导入"""
    print("\n" + "=" * 50)
    print("导入测试")
    print("=" * 50)

    imports_to_test = [
        ('json', 'JSON 处理'),
        ('asyncio', '异步支持'),
        ('datetime', '日期时间'),
        ('sys', '系统功能')
    ]

    success_count = 0

    for module_name, description in imports_to_test:
        try:
            __import__(module_name)
            print(f"✓ {module_name}: {description} - 可用")
            success_count += 1
        except ImportError:
            print(f"✗ {module_name}: {description} - 不可用")

    print(f"\n基础模块: {success_count}/{len(imports_to_test)} 可用")

    # 测试可选依赖
    optional_imports = [
        ('httpx', 'HTTP 客户端'),
        ('fastapi', 'Web 框架'),
        ('uvicorn', 'ASGI 服务器'),
        ('fastmcp', 'MCP 框架')
    ]

    optional_success = 0

    print("\n可选依赖:")
    for module_name, description in optional_imports:
        try:
            __import__(module_name)
            print(f"✓ {module_name}: {description} - 已安装")
            optional_success += 1
        except ImportError:
            print(f"✗ {module_name}: {description} - 未安装")

    print(f"\n可选模块: {optional_success}/{len(optional_imports)} 已安装")

    if optional_success < len(optional_imports):
        print("\n安装缺失依赖:")
        print("pip install fastmcp fastapi uvicorn httpx sse-starlette")

    return success_count == len(imports_to_test)

def show_project_structure():
    """显示项目结构"""
    print("\n" + "=" * 50)
    print("项目结构")
    print("=" * 50)

    import os

    for root, dirs, files in os.walk('.'):
        level = root.replace('.', '').count(os.sep)
        indent = ' ' * 2 * level
        print(f"{indent}{os.path.basename(root)}/")
        subindent = ' ' * 2 * (level + 1)
        for file in files:
            if not file.startswith('.'):
                print(f"{subindent}{file}")

def main():
    """主函数"""
    print("MCP Server & Client 设置测试")
    print(f"Python 版本: {sys.version}")
    print(f"当前时间: {datetime.now()}")

    # 基本功能测试
    basic_ok = test_basic_functionality()

    # 导入测试
    imports_ok = test_imports()

    # 显示项目结构
    show_project_structure()

    print("\n" + "=" * 50)
    print("测试总结")
    print("=" * 50)

    if basic_ok and imports_ok:
        print("✓ 基础环境: 正常")
        print("\n下一步:")
        print("1. 安装依赖: pip install fastmcp fastapi uvicorn httpx sse-starlette")
        print("2. 启动服务器: cd mcpservice1 && python server.py")
        print("3. 运行客户端: cd mcpclient1 && python client.py")
    else:
        print("✗ 环境检查失败")
        print("请检查 Python 安装和基础模块")

if __name__ == "__main__":
    main()