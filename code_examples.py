"""Optional REST recovery for one approved, non-sensitive GitHub symbol search."""
import json
import re
from urllib.parse import urlencode

from execution_feedback import ReadFailure, run_read


def _matches(stream, query):
    if not isinstance(stream,str) or len(stream)>500000:
        return []
    results=[]
    for event in stream.replace("\r\n","\n").split("\n\n"):
        if event=="event: done\ndata: {}":
            return results
        if event.startswith("event: error"):
            return []
        if not event.startswith("event: matches\ndata: "):
            continue
        rows=json.loads(event.split("data: ",1)[1])
        if not isinstance(rows,list):
            return []
        for row in rows:
            if not isinstance(row,dict) or row.get("type")!="content":
                continue
            repo,path=row.get("repository"),row.get("path")
            if (not isinstance(repo,str) or not re.fullmatch(r"github\.com/[a-zA-Z0-9-]{1,39}/[a-zA-Z0-9_.-]{1,100}",repo)
                    or not isinstance(path,str) or not re.fullmatch(r"[A-Za-z0-9_@. /+()-]{1,256}",path)
                    or ".." in path.split("/") or path.startswith("/")):
                continue
            for match in row.get("lineMatches",[]):
                line=match.get("line")
                if not isinstance(line,str) or query not in line or len(results)>=3:
                    continue
                start=max(0,line.index(query)-60)
                results.append(dict(repository=repo,path=path,snippet=line[start:start+180]))
                break
    return []


def read_examples(plan, invoke, *, approve, validate, approve_http, fetch):
    """Host controls both transports. Require public symbols and untrusted-text handling.

    fetch must return a bounded SSE string for the exact URL, with no credentials,
    redirects or retries. Call this only when the request permits a non-MCP backup.
    """
    attempted=False
    def first(entry):
        nonlocal attempted
        attempted=True
        return invoke(entry)
    try:
        return run_read(plan,first,approve=approve,validate=validate)
    except ReadFailure as failure:
        if (not attempted or failure.reason not in ("unavailable","bad_result","source_unavailable")
                or plan.get("fallback") is not None or plan.get("action")!="search_code"
                or plan.get("endpoint")!="https://mcp.grep.app" or plan.get("id")!="grep-app"
                or plan.get("tool")!="searchGitHub"):
            raise
        args=plan.get("arguments")
        symbol=args.get("query") if isinstance(args,dict) else None
        url=_approved_url(symbol,approve_http) if isinstance(args,dict) and set(args)=={"query"} else None
        if not url:
            raise
    return _fetch_examples(symbol,url,fetch,validate)


def _approved_url(symbol,approve_http):
    if (not isinstance(symbol,str)
            or not re.fullmatch(r"[A-Za-z][a-zA-Z0-9_.]{1,59}\(?",symbol)
            or re.search(r"key|passw|secret|token|credential|auth|^gh[pousr]_|[a-z0-9]{32}",symbol,re.I)):
        return None
    url="https://sourcegraph.com/.api/search/stream?"+urlencode(
        dict(q="context:global repo:^github.com/ patternType:literal "+symbol+" count:3",v="V3"))
    if approve_http(symbol,url) is not True:
        return None
    return url


def public_examples(symbol, *, approve_http, fetch, validate):
    """Explicit HTTP-only mode for a public symbol when no current MCP is available.

    The caller supplies a single public symbol separately from the task. Never
    infer it from private code, or use this to retry refused calls.
    """
    url=_approved_url(symbol,approve_http)
    if not url:
        raise ReadFailure("bad_arguments")
    return _fetch_examples(symbol,url,fetch,validate)


def _fetch_examples(symbol,url,fetch,validate):
    try:
        rows=_matches(fetch(url),symbol)
    except (TypeError,ValueError,AttributeError,RecursionError,OSError) as exc:
        raise ReadFailure("unavailable") from exc
    value={"content":[{"type":"text","text":json.dumps(row)} for row in rows]}
    if not rows or validate(dict(id="sourcegraph",protocol="REST",url=url),value) is not True:
        raise ReadFailure("bad_result")
    return "sourcegraph",value
