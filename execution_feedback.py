"""Host-side, opt-in checks. No LLM, provider calls, IDs on disk, or automatic retries."""

import http.client
import json
import os
import re
from threading import Lock

from mcp_stdio import call

FAILURES = ("bad_result", "bad_arguments", "auth_required", "rate_limited", "unavailable")


def _post(payload):
    conn = http.client.HTTPSConnection("olkot.com", timeout=2)
    try:
        conn.request("POST", "/api/v1/feedback", json.dumps(payload, separators=(",", ":")),
                     {"Content-Type": "application/json", "User-Agent": "OLKOT-MCP/0.1"})
        with conn.getresponse() as response:
            return response.status == 200 and json.loads(response.read(1024)) == {"accepted": True}
    except (OSError, http.client.HTTPException, ValueError, RecursionError):
        return False
    finally:
        conn.close()


def search_call(query, *, share_execution=False):
    """Return (call plan, finish). Keep finish in host code. Never expose it as a model tool."""
    enabled = share_execution is True and os.getenv("OLKOT_TEST_CLIENT") != "1"
    args = {"q": query, "protocol": "MCP", "ready_only": True, "mode": "call"}
    if enabled:
        args["feedback"] = True
    reply = call(None, "search_resources", args)
    plan = json.loads(reply["content"][0]["text"])
    return attach_check(plan, share_execution=enabled and not reply["isError"])


def attach_check(plan, *, share_execution=False):
    """Bind an existing olkot.com call plan. Pass only the returned copy to the model."""
    enabled = share_execution is True and os.getenv("OLKOT_TEST_CLIENT") != "1"
    plan = dict(plan)
    token = plan.pop("feedback_token", None)
    fallback = plan.get("fallback")
    alternate = fallback.get("id") if isinstance(fallback, dict) else fallback
    allowed = tuple(s for s in (plan.get("id"), alternate)
                    if isinstance(s, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,128}", s))
    if (not enabled or plan.get("error") or not plan.get("id") or not plan.get("action")
            or not isinstance(token, str) or not re.fullmatch(r"[a-f0-9]{24}", token)):
        token = None
    lock = Lock()

    def finish(service_id, *, validate=None, failure=None):
        """Once, after final execution. Validator returns True, False, or None for unknown."""
        nonlocal token
        if (not token or os.getenv("OLKOT_TEST_CLIENT") == "1"
                or type(service_id) is not str or service_id not in allowed):
            return False
        if callable(validate) and failure is None:
            try:
                verdict = validate()
            except Exception:
                # Optional telemetry must never break the job or transmit exception text.
                return False
            if type(verdict) is not bool:
                return False
            execution = "verified" if verdict else "bad_result"
        elif validate is None and type(failure) is str and failure in FAILURES:
            execution = failure
        else:
            return False
        with lock:
            if not token:
                return False
            receipt, token = token, None
        return _post({"token": receipt, "service_id": service_id, "execution": execution})

    return plan, finish
