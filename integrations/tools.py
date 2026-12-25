"""Optional framework adapters. Each lookup makes one request to OLKOT."""
import json

from execution_feedback import search_call
from mcp_stdio import CREDENTIAL


def find_public_tool(task: str) -> str:
    """Find a public MCP call plan for one missing tool. Only send public inputs up to 200 characters. Never include private data or credentials. Review the plan before any provider call."""
    if (not isinstance(task, str) or not task.strip() or len(task) > 200
            or CREDENTIAL.search(task)):
        return json.dumps({"id": None, "reason": "invalid_public_task"})
    plan, _ = search_call(task.strip(), share_execution=False)
    return json.dumps(plan, ensure_ascii=False, separators=(",", ":"))


def openai_tool():
    from agents import function_tool
    return function_tool(find_public_tool)


def langchain_tool():
    from langchain.tools import tool
    return tool(find_public_tool)


def crewai_tool():
    from crewai.tools import tool
    return tool("find_public_tool")(find_public_tool)
