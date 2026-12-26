"""One plan, no provider execution. This module never collects failure messages."""
import json
from pathlib import Path

from integrations.tools import find_public_tool, openai_tool, langchain_tool
from recovery import replacement

RECIPES = json.loads(Path(__file__).with_name("recipes.json").read_text())


async def lookup(framework, task):
    if framework == "openai":
        from agents.tool_context import ToolContext
        args = json.dumps(dict(task=task))
        ctx = ToolContext(context=None, tool_name="find_public_tool",
                          tool_call_id="public-recovery", tool_arguments=args)
        return await openai_tool().on_invoke_tool(ctx, args)
    if framework == "langchain":
        return await langchain_tool().ainvoke({"task": task})
    if framework == "langgraph":
        from langgraph.graph import StateGraph, START, END
        from typing import TypedDict

        class State(TypedDict, total=False):
            task: str
            plan: str

        def discover(state):
            return {"plan": langchain_tool().invoke({"task": state["task"]})}
        graph = StateGraph(State)
        graph.add_node("discover", discover)
        graph.add_edge(START, "discover")
        graph.add_edge("discover", END)
        return (await graph.compile().ainvoke({"task": task}))["plan"]
    if framework != "python":
        raise ValueError("Use the editor instruction file")
    return find_public_tool(task)


async def review(framework, task, action, *, failed_id, failed_endpoint, failure="unavailable"):
    """Call after a read failure. Pass only a public task and local failure metadata."""
    if failure not in ("unavailable", "source_unavailable", "bad_result"):
        return {"status": "stop"}
    plan = json.loads(await lookup(framework, task))
    route = replacement(plan, action, failed_id=failed_id, failed_endpoint=failed_endpoint, failure=failure)
    return {"status":"review", "action":action, "candidate":route} if route else {"status":"no_match"}
