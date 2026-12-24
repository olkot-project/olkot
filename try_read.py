"""Test discovery on one fixed public input. No provider calls, no telemetry."""
import argparse
import json
import os
from datetime import datetime, timezone
from unittest.mock import patch

import execution_feedback as ef

CASES = {
    "doi": ("Give the title of the paper with DOI 10.1038/nature14539", "lookup_doi"),
    "npm": ("List dependencies of the npm package express@4.21.2", "get_npm_dependencies"),
    "github": ("Get the default branch of github repo astral-sh/ruff", "get_repository_metadata"),
    "pypi": ("Which Python packages does jinja2==3.1.4 require?", "get_package_dependencies"),
}


def offline():
    """Simulate a partial response. Validate both the identifier and the requested field."""
    query, action = CASES["doi"]
    doi = "10.1038/nature14539"

    def route(name):
        return dict(id=name, tool="resolve", arguments={"doi": doi},
                    endpoint=f"https://{name}.example/mcp",
                    checked_at=datetime.now(timezone.utc).isoformat())

    plan = dict(route("primary"), action=action, fallback=route("backup"))
    reply = {"isError": False, "content": [{"text": json.dumps(plan)}]}

    def approved(op, entry):
        if op != action or entry["id"] not in {"primary", "backup"}:
            return False
        expected = route(entry["id"])
        return all(entry[k] == expected[k] for k in ("endpoint", "tool", "arguments"))

    def invoke(entry):
        data = {"doi": doi}
        if entry["id"] == "backup":
            data["title"] = "Deep learning"
        return {"structuredContent": data}

    def valid(entry, value):
        work = value.get("structuredContent", {})
        return work.get("doi") == doi and bool(work.get("title", "").strip())

    with patch.object(ef, "call", return_value=reply):
        provider, result = ef.discover_read(query, invoke, approve=approved, validate=valid)
    return {"mode": "offline", "selected": provider, "title": result["structuredContent"]["title"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", choices=CASES, help="Send one public example to olkot.com as test traffic.")
    args = parser.parse_args()
    if not args.plan:
        print(json.dumps(offline()))
        return
    query, action = CASES[args.plan]
    with patch.dict(os.environ, OLKOT_TEST_CLIENT="1"):
        plan, _ = ef.search_call(query)
    if not plan.get("id") or plan.get("action") != action:
        print(json.dumps({"plan": None, "reason": plan.get("reason") or plan.get("error") or "wrong_operation"}))
        raise SystemExit(1)
    print(json.dumps(plan, indent=2))


if __name__ == "__main__":
    main()
