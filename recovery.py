"""Recover one public read. Failed provider identity stays on the host."""
from datetime import datetime, timezone
from urllib.parse import urlsplit
from ipaddress import ip_address
import re

from execution_feedback import ReadFailure, run_read, search_call
from mcp_stdio import CREDENTIAL


def host(endpoint):
    if not isinstance(endpoint, str) or not endpoint.isascii() or re.search(r"[\s\\?#@]", endpoint):
        return None
    try:
        u = urlsplit(endpoint)
        name = (u.hostname or "").rstrip(".")
        if (u.scheme != "https" or u.port not in (443, None) or "." not in name
                or name.endswith((".local", ".localhost", ".internal"))
                or not re.fullmatch(r"[a-z0-9.-]+\.[a-z]{2,63}", name)):
            return None
    except ValueError:
        return None
    try:
        ip_address(name)
    except ValueError:
        return name
    return None


def ready(route):
    if not isinstance(route, dict) or not host(route.get("endpoint")):
        return False
    try:
        checked = datetime.fromisoformat(route["checked_at"].replace("Z", "+00:00"))
        age = (datetime.now(timezone.utc) - checked).total_seconds()
    except (KeyError, AttributeError, TypeError, ValueError, OverflowError):
        return False
    return (0 <= age < 36*3600 and isinstance(route.get("arguments"), dict)
            and all(isinstance(route.get(k), str) and route[k].strip() for k in ("id", "tool")))


def replacement(plan, action, *, failed_id, failed_endpoint, failure):
    """Return one candidate for review. Require a known pair for upstream outages."""
    if (not isinstance(plan, dict) or plan.get("error") or not action or plan.get("action") != action
            or not ready(plan) or failure not in ("unavailable", "bad_result", "source_unavailable")
            or not isinstance(failed_id, str) or not failed_id.strip() or not host(failed_endpoint)):
        return None
    same_id = plan["id"] == failed_id
    same_host = host(plan["endpoint"]) == host(failed_endpoint)
    if failure == "source_unavailable" and not (same_id and plan["endpoint"] == failed_endpoint):
        return None
    candidate = plan
    if same_id or same_host:
        candidate = plan.get("fallback")
        if not ready(candidate) or candidate.get("action", action) != action or (failure == "source_unavailable" and candidate.get("dependency") != "independent"):
            return None
    if (candidate["id"] in {failed_id, plan["id"] if candidate is not plan else None}
            or host(candidate["endpoint"]) == host(failed_endpoint)
            or (candidate is not plan and host(candidate["endpoint"]) == host(plan["endpoint"]))):
        return None
    return {k: candidate[k] for k in ("id","tool","arguments","endpoint","checked_at","free_limit","dependency") if k in candidate}


def recover_read(task, action, invoke, *, failed_id, failed_endpoint, failure, approve, validate,
                 share_execution=False):
    """One discovery, one approved replacement at most. Never retry an access refusal."""
    if (not isinstance(task, str) or not 0 < len(task.strip()) <= 200 or CREDENTIAL.search(task)
            or not action or not isinstance(failed_id, str) or not failed_id.strip() or not host(failed_endpoint)):
        raise ReadFailure("bad_arguments")
    if failure not in ("unavailable", "bad_result", "source_unavailable"):
        raise ReadFailure(failure)
    plan, finish = search_call(task.strip(), share_execution=share_execution)
    choice = replacement(plan, action, failed_id=failed_id, failed_endpoint=failed_endpoint, failure=failure)
    if not choice:
        raise ReadFailure("unavailable")
    # Preserve the original plan for its scope checks, filters and backup-specific adapters.
    use_alt = choice["id"] != plan["id"]
    if not use_alt:
        plan = dict(plan, fallback=None)

    def allowed(op, entry):
        if use_alt and entry["id"] == plan["id"]:
            return True  # simulated failure only, never handed to the transport
        return entry["id"] == choice["id"] and approve(op, entry) is True

    def dispatch(entry):
        if entry["id"] != choice["id"]:
            raise ReadFailure(failure)
        return invoke(entry)

    service, value = run_read(plan, dispatch, approve=allowed, validate=validate)
    finish(service, validate=lambda: True)
    return service, value
