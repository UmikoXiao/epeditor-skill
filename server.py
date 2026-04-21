import os
import sys
import asyncio
import shutil
from typing import List, Optional
from mcp.server.models import InitializationOptions
from mcp.server import NotificationOptions, Server
from mcp.server.stdio import stdio_server
import mcp.types as types

# --- 自动路径识别逻辑 ---
# 获取当前脚本所在的根目录 (Skill 根目录)
SKILL_ROOT = os.path.dirname(os.path.abspath(__file__))
# 核心源码路径
EPEDITOR_SETUP_DIR = os.path.join(SKILL_ROOT, "setup")
EPEDITOR_SRC_DIR = os.path.join(EPEDITOR_SETUP_DIR, "epeditor")

# 将路径注入当前进程，确保 import epeditor 成功
sys.path.insert(0, EPEDITOR_SETUP_DIR)
sys.path.insert(0, EPEDITOR_SRC_DIR)

# 验证是否能导入
try:
    import epeditor
    print(f"Epeditor loaded from: {epeditor.__file__}", file=sys.stderr)
except ImportError:
    print(f"Error: Could not find epeditor source in {EPEDITOR_SETUP_DIR}", file=sys.stderr)

# --- MCP Server 定义 ---
server = Server("epeditor-mcp-server")

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="search_parameters",
            description="Search for EnergyPlus parameters (Class, Object, Field) in an IDF file.",
            inputSchema={
                "type": "object",
                "properties": {
                    "idf_path": {"type": "string", "description": "Path to the .idf file"},
                    "keyword": {"type": "string", "description": "Keyword to search for"},
                },
                "required": ["idf_path", "keyword"],
            },
        ),
        types.Tool(
            name="run_epeditor_code",
            description="Run Python code using the epeditor library to modify IDFs or run simulations.",
            inputSchema={
                "type": "object",
                "properties": {
                    "code": {"type": "string", "description": "Python code to execute."},
                },
                "required": ["code"],
            },
        ),
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: dict | None) -> list[types.TextContent]:
    if not arguments: return []
    
    # 设置执行环境
    env = os.environ.copy()
    env["PYTHONPATH"] = f"{EPEDITOR_SETUP_DIR}:{env.get('PYTHONPATH', '')}"
    env["PATH"] = f"/usr/local/bin:/usr/bin:{env.get('PATH', '')}"

    if name == "search_parameters":
        script = os.path.join(SKILL_ROOT, "scripts", "search_parameters.py")
        proc = await asyncio.create_subprocess_exec(
            sys.executable, script, arguments["idf_path"], arguments["keyword"],
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE, env=env
        )
        stdout, stderr = await proc.communicate()
        return [types.TextContent(type="text", text=stdout.decode() + stderr.decode())]

    elif name == "run_epeditor_code":
        # 创建临时运行文件
        tmp_file = os.path.join("/tmp", "mcp_ep_run.py")
        with open(tmp_file, "w") as f:
            f.write(arguments["code"])
        
        proc = await asyncio.create_subprocess_exec(
            sys.executable, tmp_file,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE, env=env
        )
        stdout, stderr = await proc.communicate()
        return [types.TextContent(type="text", text=f"STDOUT:\n{stdout.decode()}\nSTDERR:\n{stderr.decode()}")]

    return []

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, InitializationOptions(
            server_name="epeditor-mcp",
            server_version="1.0.0",
            capabilities=server.get_capabilities(),
        ))

if __name__ == "__main__":
    asyncio.run(main())
