"""Try the real framework tool on public sample data. No model or provider call."""
import argparse
import asyncio
import json
import os

from integrations.tools import crewai_tool, langchain_tool, openai_tool

TASK = "Convert CSV to JSON `color,units\nblue,7\ngreen,9`."


def call(framework):
    inputs = {"task": TASK}
    if framework == "langchain":
        return langchain_tool().invoke(inputs)
    if framework == "crewai":
        return crewai_tool().run(**inputs)
    if framework != "openai":
        raise ValueError("Unknown framework")
    from agents.tool_context import ToolContext
    args = json.dumps(inputs)
    ctx = ToolContext(context=None, tool_name="find_public_tool",
                      tool_call_id="olkot-test", tool_arguments=args)
    return asyncio.run(openai_tool().on_invoke_tool(ctx, args))


def summarize(plan):
    def route(item):
        return (isinstance(item, dict) and item.get("id") and item.get("tool")
                and isinstance(item.get("arguments"), dict)
                and TASK.split("`")[1] in item["arguments"].values())

    if plan.get("action") != "parse_csv" or not route(plan):
        raise ValueError("No matching CSV plan. Stop and review the lookup.")
    result = {"action": plan["action"], "primary": plan["id"], "backup": None}
    alt = plan.get("fallback")
    if route(alt) and alt["id"] != plan["id"]:
        result["backup"] = alt["id"]
        result["dependency"] = alt.get("dependency", "unknown")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("framework", choices=["openai", "langchain", "crewai"])
    options = parser.parse_args()
    os.environ["OLKOT_TEST_CLIENT"] = "1"
    os.environ["OPENAI_AGENTS_DISABLE_TRACING"] = "1"
    os.environ["LANGCHAIN_TRACING_V2"] = "false"
    os.environ["LANGSMITH_TRACING"] = "false"
    os.environ["CREWAI_DISABLE_TELEMETRY"] = "true"
    os.environ["OTEL_SDK_DISABLED"] = "true"
    print(json.dumps(summarize(json.loads(call(options.framework)))))
