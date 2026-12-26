"""Optional, host-approved read of two recent public GitHub Actions runs."""

import argparse
import asyncio
import json
import os
import re

from execution_feedback import ReadFailure, attach_check, run_read
from mcp_stdio import CREDENTIAL
from response_check import response_failure
from recovery import replacement

READERS = {
    "endtext": ("https://endtext.io/mcp", "fetch_text"),
    "citrel-reader": ("https://reader.citrel.ai/mcp", "read_page"),
}
CONCLUSIONS = ("success", "failure", "cancelled", "skipped", "timed_out",
               "action_required", "neutral", "stale", "startup_failure")


class StopRead(Exception):
    """A policy or source error must not switch readers."""


async def _remote(url, name, arguments, testing):
    import httpx2
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client

    headers = {"User-Agent": "OLKOT-MCP/0.1" + (" test" if testing else "")}
    statuses = []

    async def check(response):
        statuses.append(response.status_code)
        if 300 <= response.status_code < 500:
            response.raise_for_status()

    try:
        async with asyncio.timeout(25), httpx2.AsyncClient(
            follow_redirects=False, trust_env=False, timeout=15, headers=headers,
            event_hooks={"response": [check]},
        ) as http:
            async with streamable_http_client(url, http_client=http, terminate_on_close=False) as streams:
                async with ClientSession(streams[0], streams[1], validate_tool_results=False) as session:
                    await session.initialize()
                    reply = await session.call_tool(name, arguments)
                    return reply.model_dump(by_alias=True, mode="json", exclude_none=True)
    except Exception as exc:
        if any(300 <= n < 500 for n in statuses):
            raise StopRead("access_or_redirect") from None

        def transport_failure(error):
            if isinstance(error, BaseExceptionGroup):
                return all(transport_failure(item) for item in error.exceptions)
            return isinstance(error, (TimeoutError, httpx2.TransportError))

        if transport_failure(exc) or any(n >= 500 for n in statuses):
            raise ReadFailure("unavailable") from None
        raise StopRead("mcp_error") from None


def _public_repo(repo):
    if (not isinstance(repo, str) or CREDENTIAL.search(repo)
            or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9-]{0,38}/[a-zA-Z0-9_.-]{1,100}", repo)
            or repo.split("/")[1] in (".", "..")):
        raise ValueError("Expected a public owner/repository")
    return repo


def _summary(value):
    raw = (value["structuredContent"]["text"] if "structuredContent" in value
           else value["content"][0]["text"])
    rows = json.loads(raw)["workflow_runs"]
    for row in rows:
        result = row.get("conclusion")
        if row["status"] == "completed":
            if result not in CONCLUSIONS:
                return None
        elif result is not None:
            return None
    return [dict(id=r["id"], status=r["status"], conclusion=r.get("conclusion")) for r in rows]


def public_runs(repo, *, test=True, share_execution=False, unavailable=None):
    """Call from a synchronous host. The host explicitly approves this public repository and both readers."""
    repo = _public_repo(repo)
    if unavailable is not None and unavailable not in READERS:
        raise ValueError("Expected a known reader")
    testing = test is not False or os.getenv("OLKOT_TEST_CLIENT") == "1"
    query = {"q": f"Get the recent GitHub Actions workflow runs for {repo}.",
             "mode": "call", "protocol": "MCP", "ready_only": True}
    sharing = share_execution is True and not testing
    if sharing:
        query["feedback"] = True
    url = f"https://api.github.com/repos/{repo}/actions/runs?per_page=2"

    def approve(action, entry):
        return (action == "list_builds" and isinstance(entry["id"], str)
                and READERS.get(entry["id"]) == (entry["endpoint"], entry["tool"])
                and entry["arguments"] == {"url": url})

    def invoke(entry):
        reply = asyncio.run(_remote(entry["endpoint"], entry["tool"], entry["arguments"], testing))
        body = reply.get("structuredContent") or {}
        if not isinstance(body, dict):
            raise ReadFailure("bad_result")
        status = int(body.get("status", 200))
        if body.get("upstream_status", 200) != 200:
            raise StopRead("source_unavailable")
        if body.get("final_url", url) != url or 300 <= status < 400:
            raise StopRead("verify_repository_address")
        if reply.get("isError") or response_failure(reply, public_fetch=True) in ("auth_required", "rate_limited"):
            raise StopRead("provider_refused")
        if status >= 400:
            raise StopRead("source_unavailable")
        return reply

    try:
        reply = asyncio.run(_remote("https://olkot.com/mcp", "search_resources", query, testing))
        if reply.get("isError") or len(reply.get("content", [])) != 1:
            raise StopRead("discovery_failed")
        raw = json.loads(reply["content"][0]["text"])
        if (not isinstance(raw, dict) or raw.get("action") != "list_builds"
                or raw.get("checks") != ["builds"] or not raw.get("id") or raw.get("error")):
            raise StopRead("no_matching_plan")
        plan, finish = attach_check(raw, share_execution=sharing)
        if unavailable:
            alternate = replacement(plan, "list_builds", failed_id=unavailable,
                                    failed_endpoint=READERS[unavailable][0], failure="unavailable")
            if not alternate:
                raise StopRead("no_replacement")
            plan = dict(alternate, action="list_builds", checks=["builds"])
        elif isinstance(plan.get("fallback"), dict) and plan["fallback"].get("action", "list_builds") != "list_builds":
            plan = dict(plan, fallback=None)
        provider, value = run_read(plan, invoke, approve=approve,
                                   validate=lambda _, v: _summary(v) is not None)
        runs = _summary(value)
        report = {"repository": repo, "reader": provider, "used_backup": provider != raw["id"] or bool(unavailable),
                  "runs": runs}
        if sharing:
            report["feedback_accepted"] = finish(provider, validate=lambda: bool(runs))
        return report
    except StopRead as exc:
        reason = str(exc)
    except ReadFailure as exc:
        reason = exc.reason
    except (KeyError, IndexError, TypeError, ValueError, AttributeError, RecursionError):
        reason = "invalid_response"
    return {"repository": repo, "reason": reason, "runs": []}


def bind(repo, *, test=True, share_execution=False, unavailable=None):
    """Bind a fixed public repository before giving an agent access. The tool takes no arguments."""
    _public_repo(repo)

    async def read_public_runs() -> str:
        """Read two recent GitHub Actions run statuses for the host-approved public repository."""
        result = await asyncio.to_thread(public_runs, repo, test=test,
                                         share_execution=share_execution, unavailable=unavailable)
        return json.dumps(result, separators=(",", ":"))

    return read_public_runs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public-repo", required=True, type=_public_repo, metavar="OWNER/REPO")
    parser.add_argument("--unavailable", choices=READERS, help="Skip one reader after a transport outage only.")
    parser.add_argument("--live", action="store_true", help="Count a real task outside test traffic.")
    parser.add_argument("--share-success", action="store_true", help="Opt in to reporting a verified read on a live task.")
    args = parser.parse_args()
    result = public_runs(args.public_repo, test=not args.live, share_execution=args.share_success,
                         unavailable=args.unavailable)
    print(json.dumps(result, separators=(",", ":")))
    raise SystemExit(0 if result["runs"] else 1)
