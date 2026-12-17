import os
import json
import httpx
from datetime import datetime
from fastmcp import FastMCP, Context

# -------------------------------------------------------------------
# Initialization & Settings
# -------------------------------------------------------------------
API_BASE_URL = os.getenv("MR_AGENT_API_URL", "http://localhost:8000/api/v1")
API_KEY = os.getenv("MR_AGENT_API_KEY", "")

mcp = FastMCP(
    name="Mr AGENT Control Hub",
    instructions="Use this toolset to delegate tasks to specialized agents (Security, Research, Coding, Ops), retrieve agent logs, and monitor workspace status."
)

# -------------------------------------------------------------------
# Helper HTTP Client
# -------------------------------------------------------------------
async def call_api(method: str, endpoint: str, payload: dict = None) -> dict:
    headers = {"Authorization": f"Bearer {API_KEY}"} if API_KEY else {}
    async with httpx.AsyncClient() as client:
        try:
            url = f"{API_BASE_URL}{endpoint}"
            response = await client.request(method, url, json=payload, headers=headers, timeout=30.0)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as err:
            return {"status": "error", "message": str(err)}

# -------------------------------------------------------------------
# MCP TOOLS (Executable Actions)
# -------------------------------------------------------------------

@mcp.tool()
async def execute_task(agent_id: str, task_description: str, priority: str = "normal") -> dict:
    """
    Submits a task to a specific Mr AGENT module.
    
    Args:
        agent_id: ID of the agent (e.g., 'researcher', 'coder', 'security', 'coordinator')
        task_description: Detailed instruction of what the agent needs to perform.
        priority: Task priority level ('low', 'normal', 'high', 'critical')
    """
    payload = {
        "agent_id": agent_id,
        "task": task_description,
        "priority": priority,
        "created_at": datetime.utcnow().isoformat()
    }
    return await call_api("POST", "/tasks/submit", payload)


@mcp.tool()
async def get_task_status(task_id: str) -> dict:
    """
    Checks the status and output of an asynchronous agent task.
    """
    return await call_api("GET", f"/tasks/{task_id}")


@mcp.tool()
async def toggle_agent_status(agent_id: str, active: bool) -> dict:
    """
    Enable or disable a specific agent service in the workspace.
    """
    return await call_api("POST", f"/agents/{agent_id}/toggle", {"active": active})


@mcp.tool()
async def run_agent_workflow(workflow_name: str, parameters: dict) -> dict:
    """
    Triggers a multi-agent orchestrated workflow sequence.
    """
    return await call_api("POST", f"/workflows/{workflow_name}/trigger", parameters)

# -------------------------------------------------------------------
# MCP RESOURCES (Readable Context & Data Feeds)
# -------------------------------------------------------------------

@mcp.resource("mr-agent://system/status")
async def get_system_status() -> str:
    """Returns real-time status of all agents and system health."""
    data = await call_api("GET", "/system/status")
    return json.dumps(data, indent=2)


@mcp.resource("mr-agent://logs/active")
async def get_active_logs() -> str:
    """Returns recent log outputs from active agent routines."""
    data = await call_api("GET", "/logs/recent")
    return json.dumps(data, indent=2)

# -------------------------------------------------------------------
# MCP PROMPTS (Pre-built AI Workflows)
# -------------------------------------------------------------------

@mcp.prompt()
def triage_security_incident(incident_details: str) -> str:
    """Generates a structured prompt to trigger the Security Audit Agent."""
    return f"""
    You are acting as the Security Lead in Mr AGENT.
    Analyze the following security event details and delegate sub-tasks:
    
    Event Data:
    {incident_details}
    
    Instructions:
    1. Call tool `execute_task` with `agent_id='security'` to scan affected endpoints.
    2. Call tool `execute_task` with `agent_id='coder'` to draft a fix patch.
    """

# -------------------------------------------------------------------
# Execution Entry Point
# -------------------------------------------------------------------
if __name__ == "__main__":
    mcp.run()
