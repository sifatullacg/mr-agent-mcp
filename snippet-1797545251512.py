import os
import json
import httpx
import asyncio
from datetime import datetime
from fastmcp import FastMCP, Context

API_BASE_URL = os.getenv("MR_AGENT_API_URL")
if not API_BASE_URL:
    raise RuntimeError("Environment variable MR_AGENT_API_URL is required.")

API_KEY = os.getenv("MR_AGENT_API_KEY", "")

mcp = FastMCP(
    name="Mr AGENT Control Hub",
    instructions=(
        "Use this toolset to delegate tasks to specialized agents "
        "(Security, Research, Coding, Ops), retrieve agent logs, "
        "and monitor workspace status. "
        "All calls go through the internal API."
    )
)

async def call_api(method: str, endpoint: str, payload: dict = None) -> dict:
    url = f"{API_BASE_URL.rstrip('/')}/{endpoint.lstrip('/')}"
    headers = {"Authorization": f"Bearer {API_KEY}"} if API_KEY else {}

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.request(method, url, json=payload, headers=headers)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            return {
                "status": "error",
                "message": f"HTTP {e.response.status_code}: {e.response.text[:200]}",
                "http_code": e.response.status_code,
            }
        except httpx.RequestError as e:
            return {
                "status": "error",
                "message": f"Network/timeout error: {str(e)[:200]}",
            }

@mcp.tool()
async def submit_task(
    task_type: str,
    description: str,
    agent_id: str | None = None,
    ctx: Context = None
) -> dict:
    payload = {
        "type": task_type,
        "description": description,
        "agent_id": agent_id,
        "submitted_at": datetime.utcnow().isoformat() + "Z",
    }
    result = await call_api("POST", "/tasks/submit", payload)
    if ctx:
        await ctx.info(f"Task submitted: {payload}")
    return result

@mcp.tool()
async def get_task(task_id: str) -> dict:
    return await call_api("GET", f"/tasks/{task_id}")

@mcp.tool()
async def toggle_agent(agent_id: str, enabled: bool) -> dict:
    payload = {"enabled": enabled}
    return await call_api("POST", f"/agents/{agent_id}/toggle", payload)

@mcp.tool()
async def trigger_workflow(workflow_name: str, input_data: dict | None = None) -> dict:
    payload = input_data or {}
    return await call_api("POST", f"/workflows/{workflow_name}/trigger", payload)

@mcp.tool()
async def list_agents() -> dict:
    return await call_api("GET", "/agents")

@mcp.tool()
async def get_agent(agent_id: str) -> dict:
    return await call_api("GET", f"/agents/{agent_id}")

@mcp.tool()
async def get_system_status() -> dict:
    return await call_api("GET", "/system/status")

@mcp.tool()
async def get_recent_logs(limit: int = 50) -> dict:
    return await call_api("GET", f"/logs/recent?limit={limit}")

@mcp.resource("mr-agent://agents/all")
async def list_agents_resource() -> str:
    data = await call_api("GET", "/agents")
    return json.dumps(data, indent=2)

@mcp.resource("mr-agent://system/status")
async def system_status_resource() -> str:
    data = await call_api("GET", "/system/status")
    return json.dumps(data, indent=2)

def main():
    """Entry point for CLI: mr-agent-mcp"""
    asyncio.run(mcp.run(transport="stdio"))