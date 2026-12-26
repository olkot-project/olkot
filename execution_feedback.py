"""Host-side, opt-in checks. No LLM, provider calls, IDs on disk, or repeated attempts on a service."""

import http.client
import json
import os
import re
from threading import Lock

from mcp_stdio import call
from response_check import response_failure, meets_requirements, national_holidays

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


class ReadFailure(Exception):
    """Classified host error. Never include the response or a credential."""

    def __init__(self, reason):
        if reason not in FAILURES and reason not in ("source_unavailable","source_not_found","source_forbidden","issue_converted","readme_unavailable"):
            raise ValueError("Unknown read failure")
        self.reason = reason
        super().__init__(reason)


def _distinct_public_hosts(first, second):
    """Only compare origins. The host still checks exact URLs and their safety."""
    from urllib.parse import urlsplit
    try:
        origins = [urlsplit(url) for url in (first, second)]
        if any(o.scheme != "https" or not o.hostname or o.username is not None
               or o.port not in (None, 443) for o in origins):
            return False
        return len({o.hostname.rstrip(".") for o in origins}) == 2
    except (TypeError, ValueError, AttributeError):
        return False


def _page_failure(value):
    """Check upstream HTTP status inside a successful MCP result before validation."""
    if not isinstance(value, dict):
        return None
    data = value.get("structuredContent") or value
    blocks = value.get("content")
    if data is value and isinstance(blocks, list) and len(blocks) == 1 and isinstance(blocks[0], dict):
        text = blocks[0].get("text")
        if isinstance(text, str):
            span = re.match(r"(?:Source: [^\r\n]+\r?\n)?Part (\d{1,12})-(\d{1,12}) of (\d{1,12}) characters\b",
                            text.lstrip()[:1024], re.I | re.ASCII)
            if span and (int(span[1]) != 0 or int(span[2]) != int(span[3])):
                return "bad_result"
        if isinstance(text, str) and text.lstrip().startswith("{"):
            try:
                data = json.loads(text)
            except (ValueError, RecursionError):
                return "bad_result"
    if not isinstance(data, dict):
        return None
    code = str(data.get("status_code", data.get("status", 200))).lower()
    if code in ("401","402","403"):
        return "auth_required"
    if code == "429":
        return "rate_limited"
    if code not in ("200","ok","success") or data.get("error") or data.get("truncated"):
        return "bad_result"
    if "markdown" in data and not (isinstance(data["markdown"], str) and data["markdown"].strip()):
        return "bad_result"
    return None


def _source_key(entry):
    """Ephemeral cache key. Never store the URL or pass it to telemetry."""
    from urllib.parse import urlsplit
    url = entry["arguments"].get("url")
    if isinstance(url, str) and url.startswith("https://"):
        try:
            host = urlsplit(url).hostname
        except ValueError:
            return None
        if host:
            return entry["endpoint"], hash(host.lower().rstrip("."))


def _source_denied(entry, value):
    # Only an explicit upstream response can narrow a refusal. Transport
    # errors, ambiguous challenges and rate limits keep endpoint scope.
    if not isinstance(value, dict) or value.get("isError") or value.get("error"):
        return False
    data = value.get("structuredContent")
    blocks = value.get("content")
    if data is None and isinstance(blocks, list) and len(blocks) == 1 and isinstance(blocks[0], dict):
        try:
            data = json.loads(blocks[0].get("text", ""))
        except (ValueError, TypeError, RecursionError):
            return False
    if not isinstance(data, dict):
        return False
    # A metadata reader can report the target's denial even when the tool
    # itself accepts anonymous calls. Keep other origins usable.
    if (entry.get("tool") in ("check_meta_tags","check_opengraph")
            and data.get("status")==403 and data.get("url")==entry["arguments"].get("url")
            and isinstance(data.get("meta"),dict) and not data.get("error")
            and data.get("finalUrl",data["url"])==data["url"]
            and data.get("redirected",False) is False
            and data["meta"].get("title") in ("Attention Required! | Cloudflare","Just a moment...")):
        return True
    return (data.get("error") == "fetch_failed" and data.get("detail") == "Upstream returned HTTP 403.") or (
        data.get("status") == 403 and data.get("url") == entry["arguments"]["url"]
        and not data.get("error") and (
            data.get("rendered") is False or (
                data.get("finalUrl") == data.get("url")
                and type(data.get("redirectCount")) is int and data["redirectCount"] == 0
                and isinstance(data.get("headers"), list) and bool(data["headers"])
                and all(isinstance(row, dict) and isinstance(row.get("name"), str)
                        and isinstance(row.get("value"), str) for row in data["headers"])
            )
        )
    )


class ReadSession:
    """Short-lived negative cache per host workflow. Never retain task inputs."""

    def __init__(self, *, clock=None):
        from time import monotonic
        self._clock = clock or monotonic
        self._blocked = {}
        self._lock = Lock()

    def _defer(self, endpoint, reason):
        if reason not in ("rate_limited", "auth_required", "unavailable"):
            return
        with self._lock:
            now = self._clock()
            self._blocked = {key: state for key, state in self._blocked.items() if state[0] > now}
            if len(self._blocked) >= 128:
                self._blocked.pop(next(iter(self._blocked)))
            self._blocked[endpoint] = (now + (30 if reason == "unavailable" else 300), reason)

    def _reason(self, endpoint):
        with self._lock:
            state = self._blocked.get(endpoint)
            if state and self._clock() < state[0]:
                return state[1]
            self._blocked.pop(endpoint, None)
            return None

    def run_read(self, plan, invoke, *, approve, validate, public_alternative=None):
        """Apply the same approval checks to every call, including after a cached refusal."""
        return run_read(plan, invoke, approve=approve, validate=validate,
                        public_alternative=public_alternative, session=self)


def run_read(plan, invoke, *, approve, validate, public_alternative=None, session=None):
    """Run an approved public read, then at most one separately approved fallback.

    The host owns transport, deadlines, scope checks and content validation.
    Return (service id, verified value). No feedback is sent by this function.
    """
    from copy import deepcopy
    from datetime import datetime, timezone

    action = plan.get("action")
    if not action or plan.get("error"):
        raise ValueError("Expected a call plan")
    failure = ReadFailure("unavailable")
    for index, item in enumerate((plan, plan.get("fallback"))):
        if not isinstance(item, dict) or not item.get("id"):
            break
        if index and (item["id"] == plan["id"] or item.get("endpoint") == plan["endpoint"]):
            break
        if index:
            if not _distinct_public_hosts(plan.get("endpoint"), item.get("endpoint")):
                break
            from package_index import BASE, bound_index
            args=item.get("arguments")
            indexed=isinstance(args,dict) and str(args.get("url","")).startswith(BASE)
            if indexed and not bound_index(plan,item):
                break
            if failure.reason == "source_unavailable" and item.get("dependency") != "independent" and not indexed:
                break
        entry = {key: deepcopy(item.get(key)) for key in
                 ("id", "endpoint", "tool", "arguments", "checked_at")}
        if "free_limit" in item:
            entry["free_limit"] = item["free_limit"]
        if (not isinstance(entry["arguments"], dict) or not entry["tool"]
                or not isinstance(entry["endpoint"], str) or not entry["endpoint"].startswith("https://")):
            break
        try:
            checked = datetime.fromisoformat(entry["checked_at"].replace("Z", "+00:00"))
            age = (datetime.now(timezone.utc) - checked).total_seconds()
        except (ValueError, TypeError, AttributeError, OverflowError):
            break
        approval_action=action
        if action=="lookup_country" and index and "url" in entry["arguments"]:
            code=plan["arguments"].get("query")
            if (plan["id"]!="country-generator" or plan.get("checks") or not isinstance(code,str)
                    or not re.fullmatch("[A-Z]{2}",code) or entry["id"]!="eat-sleep-code-toolbox"
                    or entry["tool"]!="fetch_as_markdown" or entry["endpoint"]!="https://toolbox.eat-sleep-code.com/mcp"
                    or entry["arguments"]!={"url":"https://api.worldbank.org/v2/country/"+code+"?format=json"}):
                break
            approval_action="extract_page"
        if not 0 <= age < 36 * 3600 or approve(approval_action, deepcopy(entry)) is not True:
            break
        if index and failure.reason == "rate_limited" and not _distinct_public_hosts(plan["endpoint"], entry["endpoint"]):
            raise failure
        if index and failure.reason == "auth_required":
            previous = plan["endpoint"]
            if (not callable(public_alternative)
                    or not _distinct_public_hosts(previous, entry["endpoint"])
                    or public_alternative(action, previous, entry["endpoint"]) is not True):
                raise failure
        deferred = session._reason(entry["endpoint"]) if session is not None else None
        source = _source_key(entry) if session is not None else None
        if source and not deferred:
            deferred = session._reason(source)
        cache_key = entry["endpoint"]
        try:
            if deferred:
                raise ReadFailure(deferred)
            value = invoke(deepcopy(entry))
            if (action=="extract_page" and entry.get("id")=="readm3"
                    and plan.get("checks")==["plain_body"] and isinstance(value,dict)
                    and not value.get("isError") and not value.get("error")):
                # This reader prefixes its native text with a Markdown citation.
                blocks=value.get("content")
                if isinstance(blocks,list) and len(blocks)==1 and isinstance(blocks[0],dict):
                    raw=blocks[0].get("text")
                    url=entry.get("arguments",{}).get("url","")
                    header=re.fullmatch(r"# [^\r\n]+\r?\n\r?\nSource: "+re.escape(url)+
                        r" \(text, [0-9,]+ characters\)\r?\n\r?\n(.+)",raw,re.S) if isinstance(raw,str) else None
                    if header:
                        value=dict(value,content=[dict(type="text",text=header[1])])
            if action=="get_repository_metadata" and entry["id"] in ("gitpicker","sidetrip") and isinstance(value,dict):
                blocks=value.get("content")
                if isinstance(blocks,list) and len(blocks)==1 and isinstance(blocks[0],dict):
                    msg=blocks[0].get("text")
                    if isinstance(msg,str) and re.fullmatch(r"仓库不存在|No public repository [\w.-]+/[\w.-]+ was found\.",msg.strip()):
                        raise ReadFailure("source_not_found")
            if (action=="extract_page" and entry["id"]=="readient" and plan.get("checks")==["plain_body"]):
                from response_check import rfc_text
                value=rfc_text(entry,value)
                if value is None:
                    raise ReadFailure("bad_result")
            # Drop only a known provider credit after a complete, URL-bound
            # result. Never concatenate prose, instructions or partial results.
            if (entry.get("id")=="botthru" and entry.get("tool")=="read_url"
                    and action in ("get_github_release","extract_page","read_robots_txt","get_repository_readme")
                    and isinstance(value,dict) and not value.get("isError")):
                blocks=value.get("content")
                if (isinstance(blocks,list) and len(blocks)==2
                        and all(isinstance(b,dict) and b.get("type")=="text" and isinstance(b.get("text"),str) for b in blocks)
                        and blocks[1]["text"].startswith("BotThru — the drive-thru for AI agents")
                        and len(blocks[1]["text"])<=512):
                    try:
                        doc=json.loads(blocks[0]["text"])
                    except (ValueError,RecursionError):
                        doc=None
                    if (isinstance(doc,dict) and doc.get("ok") is True and doc.get("status")==200
                            and doc.get("truncated") is False and isinstance(doc.get("final_url"),str)
                            and (doc["final_url"]==entry["arguments"].get("url") or
                                 (action=="get_github_release" and re.fullmatch(
                                     r"https://github\.com/[^/]+/[^/]+/releases/latest",entry["arguments"].get("url",""))
                                  and doc["final_url"].startswith(entry["arguments"]["url"][:-6]+"tag/")))):
                        value=dict(value,content=blocks[:1])
            # A structured upstream failure can only restrict retries. Never
            # use provider text as a routing instruction or an authorization.
            envelope = value.get("structuredContent") if isinstance(value, dict) else None
            if isinstance(envelope, dict) and envelope.get("upstream_status") in (500, 502, 503, 504):
                raise ReadFailure("source_unavailable")
            if action in ("get_github_release","read_page_link_preview","extract_page","check_sitemap","get_repository_issue","get_repository_readme",
                          "read_redirect_chain","extract_pdf_text","extract_pdf_tables"):
                from response_check import document_status
                upstream = document_status(entry,value)
                if upstream:
                    # A second reader cannot change a missing or forbidden document.
                    # Do not disable this endpoint for unrelated sites.
                    raise ReadFailure(upstream)
            # A provider can wrap a truncated upstream 429 in a JSON parser error.
            # Never classify arbitrary code snippets containing that string.
            if (action=="search_code" and entry["id"]=="grep-app" and entry["tool"]=="searchGitHub"
                    and entry["endpoint"]=="https://mcp.grep.app" and isinstance(value,dict)):
                blocks=value.get("content")
                if isinstance(blocks,list) and len(blocks)==1 and isinstance(blocks[0],dict):
                    message=blocks[0].get("text")
                    if isinstance(message,str) and re.fullmatch(
                            r"""Unexpected token 'T', "Too Many R(?:equests)?"\.\.\. is not valid JSON""",message.strip()):
                        raise ReadFailure("rate_limited")
            reason = response_failure(
                value, public_fetch="url" in entry["arguments"],
                require_complete=action in ("get_repository_readme", "list_repository_files", "extract_pdf_text"),
            )
            if reason:
                if source and reason == "auth_required" and _source_denied(entry, value):
                    cache_key = source
                raise ReadFailure(reason)
            if action == "extract_page":
                reason = _page_failure(value)
                if reason:
                    raise ReadFailure(reason)
        except (TimeoutError, ConnectionError):
            failure = ReadFailure("unavailable")
            if session is not None:
                session._defer(entry["endpoint"], failure.reason)
            continue
        except ReadFailure as exc:
            if session is not None and not deferred:
                session._defer(cache_key, exc.reason)
            if exc.reason == "auth_required" and not index and callable(public_alternative):
                failure = exc
                continue
            if exc.reason not in ("bad_result", "unavailable", "rate_limited", "source_unavailable"):
                raise
            failure = exc
            continue
        if action=="list_holidays" and plan.get("result_filter")=={"kind":"national_holidays"}:
            value=national_holidays(value)
            if value is None:
                failure=ReadFailure("bad_result")
                continue
        if (action == "list_builds" and entry["id"] in ("citrel-reader", "endtext")
                and str(entry["arguments"].get("url", "")).startswith("https://api.github.com/repos/")
                and "/actions/runs?" in entry["arguments"]["url"]):
            from response_check import github_runs
            value = github_runs(entry, value)
            if value is None:
                failure = ReadFailure("bad_result")
                continue
        if action in ("get_repository_readme","get_github_release"):
            from response_check import github_document
            value=github_document(action,entry,value)
            if value is None:
                failure=ReadFailure("bad_result")
                continue
        if action=="extract_page" and plan.get("checks")==["plain_body"]:
            from response_check import native_text,plain_body
            native=native_text(entry,value)
            if native is False:
                failure=ReadFailure("bad_result")
                continue
            if not native:
                value=plain_body(value)
        if (action=="extract_page" and plan.get("checks")==["coordinates"] and index
                and str(entry["arguments"].get("url","")).startswith("https://geo.api.gouv.fr/communes?")):
            from response_check import commune_point
            value=commune_point(plan,entry,value)
            if value is None:
                failure=ReadFailure("bad_result")
                continue
        if approval_action!=action:
            from response_check import world_bank_capital
            value=world_bank_capital(plan,entry,value)
            if value is None:
                failure=ReadFailure("bad_result")
                continue
        check_entry=entry
        if (action=="extract_page" and plan.get("checks")==["paper_matches"]
                and isinstance(plan.get("result_filter"),dict)
                and plan["result_filter"].get("kind")=="paper_matches"):
            from response_check import filter_papers
            value=filter_papers(plan,entry,value)
            if not value:
                failure=ReadFailure("bad_result")
                continue
            check_entry=plan
        if index and indexed:
            from package_index import read_index
            if read_index(action,entry["arguments"]["url"],value) is None:
                failure=ReadFailure("bad_result")
                continue
        if not meets_requirements(plan, check_entry, value):
            failure = ReadFailure("bad_result")
            continue
        if action=="extract_page" and plan.get("checks")==["plain_body"] and native:
            value=plain_body(value)
        verdict = validate(entry, value)
        if verdict is True:
            return entry["id"], value
        if verdict is not False:
            raise ValueError("Content validator must return a boolean")
        failure = ReadFailure("bad_result")
    raise failure


def discover_read(query, invoke, *, approve, validate, session=None,
                  public_alternative=None, share_execution=False):
    """Discover one public read on demand using the host's transport and policy.

    Use only after a capability is missing or stale. The return is (provider_id,
    verified_result). A missing plan raises ReadFailure. For detailed discovery
    reasons or an existing plan, use search_call / run_read separately.
    """
    plan, finish = search_call(query, share_execution=share_execution)
    if not plan.get("id") or not plan.get("action") or plan.get("error"):
        raise ReadFailure("unavailable")
    rejected = None

    def attempt(entry):
        nonlocal rejected
        rejected = None
        return invoke(entry)

    def check(entry, result):
        nonlocal rejected
        provider = entry["id"]
        verdict = validate(entry, result)
        if verdict is False:
            rejected = provider
        return verdict

    try:
        provider, result = run_read(plan, attempt, approve=approve, validate=check,
                                    public_alternative=public_alternative, session=session)
    except ReadFailure as exc:
        if rejected and exc.reason == "bad_result":
            finish(rejected, failure="bad_result")
        raise
    finish(provider, validate=lambda: True)
    return provider, result
