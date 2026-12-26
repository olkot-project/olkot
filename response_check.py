"""Classify MCP envelopes before the host checks task-specific output."""

import json
import re


def response_failure(value, *, public_fetch=False, require_complete=False):
    if not isinstance(value, dict):
        return "bad_result" if value is None else None
    if isinstance(value.get("error"), dict) and value["error"].get("code") == -32602:
        return "bad_arguments"
    body = value.get("structuredContent") or value
    blocks = value.get("content")
    text = ""
    if isinstance(blocks, list):
        if not blocks and body is value:
            return "bad_result"
        if blocks and isinstance(blocks[0], dict):
            text = blocks[0].get("text") or ""
            if not isinstance(text, str):
                return "bad_result"
            if body is value and text.lstrip().startswith("{"):
                try:
                    body = json.loads(text)
                except (ValueError, RecursionError):
                    pass  # Raw source code can also begin with a brace.
    if require_complete:
        if isinstance(body,dict) and "pagesRead" in body and "totalPages" in body:
            pages=body["pagesRead"]
            n=body["totalPages"]
            if (type(n) is not int or n<=0 or not isinstance(pages,list) or len(pages)!=n
                    or any(type(page) is not int or page!=i for i,page in enumerate(pages,1))
                    or body.get("start",0)!=0 or not isinstance(body.get("text"),str)
                    or not body["text"].strip()):
                return "bad_result"
        if re.search(r"\b(?:text|document) is [\d,]+ characters long[.;, ]+only the first [\d,]+ (?:characters )?are included\b",text[:1200],re.I):
            return "bad_result"
        # A successful MCP envelope may contain only the first window of a document.
        if isinstance(body, dict) and (
            body.get("truncated") is True or body.get("hasMore") is True
            or type(body.get("nextStart")) is int and body["nextStart"] > 0
        ):
            return "bad_result"
        if re.search(r"(?:文件树被 GitHub 截断|列表不完整|(?:tree|listing) (?:was |is )?truncated[.,])",text[-256:],re.I):
            return "bad_result"
    if public_fetch:
        # Upstream failures can arrive as successful JSON-RPC text blocks.
        if re.match(
            r"^(?:Content at https?://\S+ could not be retrieved|Could not fetch URL|Access to https?://\S+ (?:is|was) denied)",
            text.strip(),
            re.I,
        ):
            return "bad_result"
        if re.match(
            r"^(?:Access to https?://\S+ is disallowed by robots\.txt"
            r"|The robots\.txt of [a-z0-9.-]+ asks programs like ours to leave"
            r"|[a-z0-9.-]+ turned our reader away with an error [45]\d\d\b)",
            text.strip(), re.I,
        ):
            return "bad_result"
        if (isinstance(body, dict) and body.get("ocr_used") is True
                and isinstance(body.get("markdown"), str) and not body["markdown"].strip()):
            return "bad_result"
        # A successful report can describe a failed fetch. Its zero entry
        # count is not evidence that the underlying sitemap was empty.
        report = body.get("report") if isinstance(body, dict) else None
        if isinstance(report, dict) and "discoveredPages" in report and isinstance(report.get("files"), list):
            if any(isinstance(item, dict) and (item.get("error") or re.fullmatch(r"[45]\d\d", str(item.get("status"))))
                   for item in report["files"]):
                return "bad_result"
        if isinstance(body, dict) and body.get("mode") == "sitemap":
            files = body.get("files")
            if isinstance(files, list) and any(
                isinstance(item, dict) and item.get("ok") is False
                and re.fullmatch(r"[45]\d\d", str(item.get("status")))
                for item in files
            ):
                return "bad_result"
        status_line = re.match(
            r"^(?:[a-z0-9.-]+ answered |HTTP )([45]\d\d)\b", text.strip(), re.I
        )
        if status_line:
            return {
                "401": "auth_required",
                "402": "auth_required",
                "403": "auth_required",
                "429": "rate_limited",
            }.get(status_line[1], "bad_result")
        if isinstance(body, dict) and (
            body.get("truncated") is True
            or body.get("ok") is False
            and not body.get("error")
            and not body.get("status")
        ):
            return "bad_result"
    if not isinstance(body, dict):
        body = {}
    status = str(body.get("status_code", body.get("status", "")))
    # A diagnostic from a validator is data. The host still has to confirm
    # that this is a result for the requested operation and input.
    diagnostic = body.get("valid") is False and not value.get("isError")
    error = not diagnostic and (
        body.get("error") or value.get("error") or value.get("isError")
    )
    message = str(body.get("message") or body.get("detail") or text)[:500]
    if (
        not error
        and not re.fullmatch("[45][0-9]{2}", status)
        and body.get("success") is not False
    ):
        # Never interpret words inside successful document content as a challenge.
        if not re.match(
            r"^(?:rate limit exceeded|free quota (?:exceeded|exhausted)|free daily limit reached|daily anonymous free limit|(?:this source.s )?daily free allowance is exhausted)",
            message,
            re.I,
        ):
            return None
    if error and re.match(r"""^Unexpected token .{1,8}, "Too Many R\.\.\." is not valid JSON$""",message.strip()):
        return "rate_limited"
    if error and re.match(r"^invalid (?:arguments|params)\b", message, re.I):
        return "bad_arguments"
    quota = body.get("error")
    if body.get("ok") is False and quota in ("rate_limited", "too_many_requests"):
        return "rate_limited"
    if isinstance(quota, str) and re.match(r"^free[ _]quota[ _](?:exhausted|exceeded)\b",quota,re.I):
        return "rate_limited"
    if status == "429" or re.search(
        r"rate limit exceeded|free[ _]quota[ _](?:exceeded|exhausted)|free daily limit reached|daily anonymous free limit|daily free allowance is exhausted|HTTP 429",
        message,
        re.I,
    ):
        return "rate_limited"
    if status in ("401", "402", "403") or re.search(
        r"HTTP (?:401|402|403)|unauthori[sz]ed|login required|api key required",
        message,
        re.I,
    ):
        return "auth_required"
    if error or body.get("success") is False or re.fullmatch("[45][0-9]{2}", status):
        return "bad_result"


# Server plans select names only. Never execute patterns or instructions from a plan.
_EVIDENCE = {
    "stars": r'\b(?:stars?|stargazers(?:_count)?)\b\W{0,10}\d',
    "forks": r'\bforks?(?:_count)?\b\W{0,10}\d',
    "branch": r'(?:default[ _-]?branch|默认分支)\W{0,12}(?!null\b)[a-z0-9_]',
    "license": r'\b(?:mit|unlicense|isc|apache[- ]?(?:license|2)|bsd[- ]?[023]|(?:a?gpl|lgpl|mpl)[- ]?[123]|python software foundation license)\b|'
               r'\b(?:licen[cs]e|spdx_id)[" ]*:\s*["`]?(?!(?:none|null|unknown|noassertion|not |missing|false)\b)[a-z][a-z0-9.-]{1,}',
    "coordinates": r'\blat(?:itude)?\b\W{0,8}\d{1,2}(?:\.\d+)?\b',
    "weather": r'(?:temp(?:erature)?(?:_c|_f|_2m)?|maxtempC|mintempC)\b\W{0,18}\d+',
    "population": r'population\W{0,12}\d+',
    "archive_status": r'"archived"\s*:\s*(?:true|false)\b',
    "dependencies": r'\b(?:requires_dist|dependencies|requirements|install_requires)\b\W{0,8}(?:\[|\{|[a-z])',
    "version": r'\bv?\d+\.\d+(?:\.\d+)?\b',
    "manifest": r'\bversion\b\W{0,8}\d+\.\d+',
    "release": r'\b(?:tag_name|tag|release|version)\b[\s\S]{0,170}?\d+\.\d+|\bv\d+\.\d+\.\d+',
    "builds": r'\b(?:workflow_runs|run_number|conclusion|in_progress|completed)\b',
    "price": r'\b(?:price|usd|cad)\b\W{0,16}\d|\$\s*\d',
    "mime": r'\b(?:application|audio|font|image|message|model|multipart|text|video)/[a-z0-9.+-]+',
    "uuid": r'\b[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}\b',
    "count": r'\b\d+\s+words?\b|\b(?:words|word_count|wordCount)\b\W{0,8}\d+',
    "title": r'\b(?:title|og:title)\b\W{0,8}(?!null\b)\w',
    "status": r'\b(?:status(?:_?code)?|http)\b\W{0,10}[1-5]\d\d\b',
    "markdown_table": r'(?m)^\s*\|?[ \t]*:?-{2,}:?[ \t]*\|[ \t]*:?-{2,}:?',
}


def _has_table(text):
    import csv
    import io
    blocks = re.findall(r"```csv\s*(.*?)```",text,re.I|re.S) or [text.strip()]
    for block in blocks:
        try:
            rows = list(csv.reader(io.StringIO(block),strict=True))
        except csv.Error:
            continue
        if len(rows)>1 and len(rows[0])>1 and all(len(row)==len(rows[0]) for row in rows):
            return True
    return False


def national_holidays(value):
    """Return a clean filtered envelope. Never leak unfiltered companion blocks."""
    if not isinstance(value,dict):
        return
    data=value.get("structuredContent")
    if data is None:
        blocks=value.get("content")
        if not isinstance(blocks,list) or len(blocks)!=1 or not isinstance(blocks[0],dict):
            return
        text=blocks[0].get("text")
        if not isinstance(text,str) or len(text)>500000:
            return
        try:
            data=json.loads(text)
        except (ValueError, RecursionError):
            return
    rows=data.get("holidays") if isinstance(data,dict) else data
    if not isinstance(rows,list) or not 1<=len(rows)<=1000:
        return
    selected=[]
    for row in rows:
        if not isinstance(row,dict) or not isinstance(row.get("date"),str):
            return
        flags=[row[field] for field in ("nationwide","global") if field in row]
        if not flags or any(type(f) is not bool or f!=flags[0] for f in flags):
            return
        if flags[0]:
            selected.append(row)
    if not selected:
        return
    result=selected
    if isinstance(data,dict):
        result={k:data[k] for k in ("country","countryCode","year") if k in data}
        result.update(holidays=selected,count=len(selected))
    envelope={"content":[{"type":"text","text":json.dumps(result,ensure_ascii=False)}]}
    if isinstance(result,dict):
        envelope["structuredContent"]=result
    return envelope



def open_graph_title(page):
    """Return (field checked, value). Only explicit Open Graph data counts."""
    if not isinstance(page, dict) or page.get("status") != 200 or page.get("error"):
        return False, None
    meta = page.get("meta")
    og = meta.get("og") if isinstance(meta, dict) else None
    if not isinstance(og, dict):
        return False, None
    title = og.get("og:title", og.get("title"))
    if title is None:
        return True, None
    if not isinstance(title, str):
        return False, None
    return True, title.strip() or None


def _objects(parts):
    for text in parts:
        start = text.lstrip()
        if start.startswith("# ") and "\n\nSource: " in start:
            start = start.partition("\n\nSource: ")[2].partition("\n")[2].strip()
        if not start.startswith("{"):
            continue
        try:
            data = json.loads(start)
        except (ValueError, RecursionError):
            continue
        if isinstance(data, dict):
            yield data


def _feed_summaries(items, limit):
    if type(limit) is not int or not 1 <= limit <= 20:
        return False
    if not isinstance(items, list) or len(items) < limit:
        return False
    links = set()
    for item in items[:limit]:
        if not isinstance(item, dict):
            return False
        link, title, summary = (item.get(k) for k in ("link", "title", "summary"))
        if not all(isinstance(s, str) and s.strip() for s in (link, title, summary)):
            return False
        if not link.startswith(("http://","https://")) or summary.strip() in (title.strip(),link):
            return False
        links.add(link)
    return len(links) == limit


def _weather(data, forecast):
    from datetime import date
    rows = data.get("weather" if forecast else "current_condition")
    if not isinstance(rows, list) or len(rows) < (3 if forecast else 1):
        return False
    last = None
    for row in rows[:3 if forecast else 1]:
        if not isinstance(row, dict):
            return False
        fields = ("maxtempC","mintempC") if forecast else ("temp_C",)
        if not all(re.fullmatch(r"-?\d{1,3}(?:\.\d+)?", str(row.get(k))) for k in fields):
            return False
        if forecast:
            try:
                day = date.fromisoformat(row.get("date"))
            except (ValueError, TypeError):
                return False
            if last and (day-last).days != 1:
                return False
            last = day
    return True



def _ocr_result(obj):
    text = obj.get("text")
    if not isinstance(text, str) or obj.get("success") is False:
        return False
    text = text.strip()
    if not any(c.isalnum() for c in text):
        return False
    return not re.fullmatch(
        r"https?://\S+|(?:error|failed):[\s\S]*|no (?:readable )?text(?: was)? (?:found|detected|recognized|extracted)[.!]?",
        text, re.I)


def _asset_matches(args, parts):
    asset = args.get("coinId")
    if not isinstance(asset, str):
        return True
    currency = args.get("quotes")
    if not isinstance(currency, str) or not currency:
        return False
    for obj in _objects(parts):
        if obj.get("id") != asset or str(obj.get("symbol","")).lower() != asset.split("-")[0].lower():
            continue
        quotes = obj.get("quotes")
        quote = quotes.get(currency) if isinstance(quotes, dict) else None
        if isinstance(quote, dict) and type(quote.get("price")) in (float, int) and quote["price"] > 0:
            return True
    return False


def _usable_links(obj):
    links = obj.get("links")
    if not isinstance(links, list):
        return False
    for row in links:
        href = row.get("href") or row.get("url") if isinstance(row,dict) else row
        if isinstance(href,str) and re.match(r"^(?:https?://|/|\.\.?/)[^\s]+$",href,re.I):
            return True
    return False


def _dependency_list(obj, args):
    rows = obj.get("direct_dependencies")
    if not isinstance(rows,list) or type(obj.get("direct_dependency_count")) is not int:
        return False
    if len(rows) != obj["direct_dependency_count"] or not all(
            isinstance(r,dict) and isinstance(r.get("name"),str) and r["name"].strip() for r in rows):
        return False
    for key in ("name","version","ecosystem"):
        value = args.get(key)
        if not isinstance(value,str) or not value or not isinstance(obj.get(key),str):
            return False
        if key=="name" and args.get("ecosystem")=="pypi":
            if re.sub("[-_.]+","-",value.lower())!=re.sub("[-_.]+","-",obj[key].lower()):
                return False
        elif value!=obj[key]:
            return False
    return True


def _open_pull(parts, entry):
    """Ignore global navigation and issue numbers without a pull request."""
    args = entry.get("arguments",{})
    if entry.get("id")=="gitpicker" and args.get("kind")=="pr":
        # The provider describes the state and repository once, above the rows.
        slug = str(args.get("owner")) + "/" + str(args.get("repo"))
        for text in parts:
            heading, _, lines = text.strip().partition("\n")
            if (re.match(re.escape(slug)+r"\s+打开的 PR 列表[，,]",heading,re.I)
                    and re.search(r"(?m)^- #[1-9]\d* \*\*[^\n]+\*\*", lines)):
                return True
    api = re.fullmatch(r"https://api\.github\.com/repos/([\w.-]+/[\w.-]+)/pulls\?state=open&per_page=5",str(args.get("url","")))
    if api:
        expected = "https://github.com/"+api[1]+"/pull/"
        for text in parts:
            if text.startswith("# ") and "\n\nSource: " in text:
                source, _, payload = text.partition("\n\nSource: ")[2].partition("\n")
                if not source.startswith(args["url"]+" "):
                    continue
                text=payload.strip()
            if not text.lstrip().startswith("["):
                continue
            try:
                rows=json.loads(text)
            except (ValueError,RecursionError):
                continue
            if not isinstance(rows,list) or not 1 <= len(rows) <= 5:
                continue
            if all(isinstance(row,dict) and row.get("state")=="open"
                   and type(row.get("number")) is int and row["number"]>0
                   and isinstance(row.get("title"),str) and row["title"].strip()
                   and str(row.get("html_url")).casefold()==(expected+str(row["number"])).casefold()
                   for row in rows):
                return True
        return False
    owner,repo = args.get("owner"),args.get("repo")
    if not owner or not repo:
        path = re.fullmatch(r"https://github\.com/([\w.-]+)/([\w.-]+)/pulls/?",str(args.get("url","")))
        if not path:
            return False
        owner,repo = path.groups()
    prefix = re.escape(f"/{owner}/{repo}/pull/")
    for obj in _objects(parts):
        for key in ("pull_requests","items","pulls","issues"):
            rows=obj.get(key)
            if isinstance(rows,list) and any(
                    isinstance(row,dict) and row.get("state")=="open" and row.get("title")
                    and re.fullmatch(r"https://github\.com"+prefix+r"[1-9]\d*",str(row.get("html_url","")),re.I)
                    for row in rows):
                return True
    for part in parts:
        match = re.search(r"\b\d[\d,]*\s+open\b", part, re.I)
        if match and re.search(prefix+r"[1-9]\d*\b",part[match.end():],re.I):
            return True
    return False


def _valid_runs(rows):
    return isinstance(rows, list) and bool(rows) and all(
        isinstance(row, dict) and type(row.get("id")) is int and row["id"] > 0 and
        row.get("status") in ("completed", "in_progress", "queued", "waiting", "pending", "requested")
        for row in rows)


def _actions_runs(parts):
    return any(_valid_runs(obj.get("workflow_runs")) for obj in _objects(parts))


def github_runs(entry, value):
    """Bind an Actions page to the requested reader, repository, page size and run IDs."""
    url = entry["arguments"].get("url")
    match = re.fullmatch(r"https://api\.github\.com/repos/([A-Za-z0-9-]+/[\w.-]+)/actions/runs"
                         r"\?per_page=([1-9]\d?|100)", url, re.ASCII) if isinstance(url, str) else None
    if (not match or not isinstance(value, dict) or value.get("isError") or value.get("error")
            or value.get("truncated")):
        return None
    reader = (entry["id"], entry["endpoint"], entry["tool"])
    if reader == ("citrel-reader", "https://reader.citrel.ai/mcp", "read_page"):
        blocks = value.get("content")
        if ("structuredContent" in value or not isinstance(blocks, list) or len(blocks) != 1
                or not isinstance(blocks[0], dict) or blocks[0].get("type") != "text"):
            return None
        text = blocks[0].get("text")
        if not isinstance(text, str) or len(text) > 2_000_000:
            return None
        header, sep, raw = text.partition("\n\n")
        if not sep or not re.fullmatch(r"Source: "+re.escape(url)+r"\nMode: plain\. No key in use: [^\r\n]{1,512}", header):
            return None
    elif reader == ("endtext", "https://endtext.io/mcp", "fetch_text"):
        data = value.get("structuredContent")
        if (not isinstance(data, dict) or data.get("ok") is not True or data.get("status") != 200
                or data.get("url") != url or data.get("final_url") != url or data.get("truncated") is not False):
            return None
        raw = data.get("text")
    else:
        return None
    if not isinstance(raw, str) or len(raw) > 2_000_000:
        return None
    try:
        payload = json.loads(raw)
    except (ValueError, RecursionError):
        return None
    if (not isinstance(payload, dict) or payload.get("truncated") or payload.get("error")
            or payload.get("status", 200) != 200 or type(payload.get("total_count")) is not int):
        return None
    rows = payload.get("workflow_runs")
    if (not _valid_runs(rows) or len(rows) != min(payload["total_count"], int(match[2]))
            or len({row["id"] for row in rows}) != len(rows)):
        return None
    for row in rows:
        expected = f"https://github.com/{match[1]}/actions/runs/{row['id']}"
        if str(row.get("html_url")).lower() != expected.lower():
            return None
    # EndText already has a structured envelope used by existing validators.
    if entry["id"] == "endtext":
        return value
    return {"content": [{"type": "text", "text": raw}]}


def _page_body(value):
    if not isinstance(value,dict):
        return ""
    items=value.get("content")
    if not isinstance(items,list) or len(items)!=1 or not isinstance(items[0],dict):
        return ""
    text=items[0].get("text")
    if not isinstance(text,str) or len(text)>2000000:
        return ""
    if text.lstrip().startswith("{"):
        try:
            obj=json.loads(text)
        except (ValueError,RecursionError):
            return ""
        if obj.get("truncated") or obj.get("error") or obj.get("ok") is False:
            return ""
        if (str(obj.get("content_type","")).partition(";")[0].strip().lower()=="text/plain"
                and isinstance(obj.get("text"),str) and obj["text"].strip()):
            return obj["text"]
        return next((obj[k] for k in ("markdown","text","content","body") if isinstance(obj.get(k),str) and obj[k].strip()),"")
    return text


def pdf_page_count(value):
    """Read a declared count only. Page sizes, dimensions and listed samples are not counts."""
    if not isinstance(value,dict) or value.get("isError"):
        return
    blocks=value.get("content")
    parts=[b["text"] for b in blocks if isinstance(b,dict) and isinstance(b.get("text"),str)] if isinstance(blocks,list) else []
    counts=set()
    # Some PDF readers expose both an Info envelope and structuredContent.info.
    # Require agreement when both declare a count. Never infer from page sizes.
    extra=[]
    for part in parts:
        if part.startswith("Info: "):
            if len(part)>100000:return
            try:
                data=json.loads(part[6:])
            except (ValueError,RecursionError):
                return
            if not isinstance(data,dict):return
            extra.append(data)
    for obj in (value.get("structuredContent"),*_objects(parts),*extra):
        if not isinstance(obj,dict):
            continue
        if obj.get("error") or obj.get("ok") is False:
            return
        for row in (obj,obj.get("metadata"),obj.get("result"),obj.get("info")):
            if not isinstance(row,dict):
                continue
            if row.get("error") or row.get("ok") is False:
                return
            for key in ("pageCount","pages","page_count","numPages","totalPages"):
                if key not in row or isinstance(row[key],list):
                    continue
                n=row[key]
                if type(n) is not int or not 0<n<10000000:
                    return
                counts.add(n)
    if len(counts)==1:
        return counts.pop()


def github_document(action, entry, value):
    """Resolve GitHub API envelopes without following links supplied by a reader."""
    import base64
    from urllib.parse import unquote
    url = entry["arguments"].get("url")
    if not isinstance(url, str):
        return value
    path = re.fullmatch(r"https://api\.github\.com/repos/([A-Za-z0-9-]+/[\w.-]+)/(readme|releases/latest)", url, re.ASCII)
    if not path:
        return value
    if (action, path[2]) not in {("get_repository_readme","readme"), ("get_github_release","releases/latest")}:
        return None
    blocks = value.get("content") if isinstance(value,dict) else None
    if not isinstance(blocks,list) or len(blocks)!=1 or not isinstance(blocks[0],dict):
        return None
    raw = blocks[0].get("text")
    if not isinstance(raw,str) or len(raw)>2000000:
        return None
    if action=="get_repository_readme" and entry.get("id")=="readm3" and entry.get("tool")=="read_url":
        header, sep, raw = raw.partition("\n\nSource: ")
        if header!="# readme" or not sep:
            return None
        citation, sep, raw = raw.partition("\n\n")
        if not sep or citation != f"{url} (text, {len(raw):,} characters)":
            return None
    # Only strip this reader's plain mode credit for the exact requested source.
    # The remaining body must be a single complete, typed release object.
    if (action=="get_github_release" and entry.get("id")=="citrel-reader"
            and entry.get("tool")=="read_page" and raw.startswith("Source: ")):
        header, sep, raw = raw.partition("\n\n")
        if not sep or not re.fullmatch(r"Source: "+re.escape(url)+r"\nMode: plain\. No key in use: [^\r\n]{1,512}",header):
            return None
    try:
        obj = json.loads(raw)
        if not isinstance(obj,dict) or obj.get("status",200)!=200 or obj.get("truncated") or obj.get("body_complete") is False:
            return None
        if any(obj.get(k,url)!=url for k in ("final_url","url_final","finalUrl","url_requested")):
            return None
        if "tag_name" not in obj and "encoding" not in obj or "url_requested" in obj:
            payload = next((obj[k] for k in ("body","text","content","markdown")
                            if isinstance(obj.get(k),str) and obj[k].lstrip().startswith("{")),None)
            if not payload:
                return None
            obj=json.loads(payload)
        if not isinstance(obj,dict) or obj.get("truncated") or obj.get("error"):
            return None
        if action=="get_github_release":
            tag=obj.get("tag_name")
            prefix="https://github.com/"+path[1]+"/releases/tag/"
            link=obj.get("html_url")
            if (not isinstance(tag,str) or not tag.strip() or not isinstance(link,str)
                    or link[:len(prefix)].casefold()!=prefix.casefold() or unquote(link[len(prefix):])!=tag
                    or obj.get("draft") is not False or obj.get("prerelease") is not False):
                return None
            # Put the actual release tag first, irrespective of component versions in the notes.
            text=json.dumps({"tag_name":tag,**obj},ensure_ascii=False)
        else:
            name=obj.get("path")
            if (not isinstance(name,str) or not re.fullmatch(r"(?:docs/|\.github/)?readme(?:\.[\w.-]+)?",name,re.I|re.ASCII)
                    or obj.get("type")!="file" or obj.get("encoding")!="base64"
                    or not isinstance(obj.get("url"),str) or not isinstance(obj.get("content"),str)
                    or obj["url"].partition("?")[0].casefold()!=(url[:-6]+"contents/"+name).casefold()):
                return None
            data=base64.b64decode(obj["content"].replace("\n","").replace("\r",""),validate=True)
            if type(obj.get("size")) is not int or len(data)!=obj["size"] or not data or b"\x00" in data:
                return None
            text=data.decode("utf-8")
    except (ValueError,RecursionError):
        return None
    return {"content":[{"type":"text","text":text}]}


def rfc_text(entry,value):
    """Accept a literal RFC with the reader's native-text footer and the correct number."""
    url=entry["arguments"].get("url")
    id_match=re.fullmatch(r"https://www\.(?:ietf|rfc-editor)\.org/rfc/rfc([1-9]\d{2,3})\.txt",str(url))
    if (not id_match or entry.get("tool")!="page_to_markdown" or not isinstance(value,dict)
            or value.get("isError") or value.get("error") or value.get("truncated")):
        return
    blocks=value.get("content")
    if not isinstance(blocks,list) or len(blocks)!=1 or not isinstance(blocks[0],dict):
        return
    raw=blocks[0].get("text")
    footer="\n\n> This address already answers in clean text: nothing had to be converted.\n"
    if not isinstance(raw,str) or len(raw)>500000 or not raw.endswith(footer):
        return
    text=raw[:-len(footer)]
    if not re.search(r"(?im)^\s*(?:Request for Comments:|RFC)\s*"+id_match[1]+r"\b",text[:1500]):
        return
    if not re.search(r"\[Page [1-9]\d*\]\s*$",text):
        return
    return {"content":[{"type":"text","text":json.dumps(dict(url=url,text=text,content_type="text/plain"))}]}


def native_text(entry,value):
    """Distinguish a complete literal text response from a rendered Markdown page."""
    if not isinstance(value,dict):
        return
    blocks=value.get("content")
    if not isinstance(blocks,list) or len(blocks)!=1 or not isinstance(blocks[0],dict):
        return
    raw=blocks[0].get("text")
    if not isinstance(raw,str) or len(raw)>2000000 or not raw.lstrip().startswith("{"):
        return
    try:
        obj=json.loads(raw)
    except (ValueError,RecursionError):
        return
    if not isinstance(obj,dict) or str(obj.get("content_type","")).partition(";")[0].strip().lower()!="text/plain":
        return
    text=obj.get("text")
    url=entry["arguments"].get("url")
    if (not isinstance(text,str) or not text.strip() or obj.get("status",200)!=200
            or obj.get("truncated") or obj.get("ok") is False or not url
            or obj.get("final_url",url)!=url or obj.get("url",url)!=url
            or type(obj.get("chars",len(text))) is not int or obj.get("chars",len(text))!=len(text)
            or re.search(r"(?i)<(?:!doctype\s+html|/?(?:html|body|script|head))\b",text)):
        return False
    return True



def plain_body(value):
    """Reduce simple Markdown to visible text, without returning a second raw payload."""
    text=_page_body(value)
    # Keep literal punctuation and code samples from a text/plain document.
    if text and any(str(o.get("content_type","")).partition(";")[0]=="text/plain"
                    for o in _objects([value["content"][0]["text"]])):
        return {"content":[{"type":"text","text":text.strip()}]}
    text=re.sub(r"(?m)^[ \t]*\x60{3,}[a-zA-Z0-9_+-]*[ \t]*$","",text)
    # A numeric citation can have a bracketed label inside a Markdown link.
    # Keep its number, and leave incomplete links for the format check to reject.
    text=re.sub(r"\[\[[ \t]*([0-9]{1,6})[ \t]*\]\]\((?:https?://|/|#)[^\s()]{1,2048}\)",r"[\1]",text)
    text=re.sub(r"!?\[([^\]\n]{0,1024})\]\([^\n)]{1,4096}\)",r"\1",text)
    text=re.sub(r"(?m)^[ \t]{0,3}(?:#{1,6}|[-*+]|>)[ \t]+","",text)
    text=re.sub(r"(\*\*|__|\x60)([^\n]{1,512}?)\1",r"\2",text)
    return {"content":[{"type":"text","text":text.strip()}]}


def _paper_matches(text,url,limit=None):
    from urllib.parse import urlsplit,parse_qs
    import xml.etree.ElementTree as ET
    # Some URL readers wrap Atom in a Markdown source header.
    if text.startswith("# ") and "\n\nSource: " in text:
        source,sep,body=text.partition("\n\nSource: ")[2].partition("\n")
        if not sep or not source.startswith(url+" "):
            return False
        text=body.strip()
    if not url.startswith("https://export.arxiv.org/api/query?") or "<!" in text:
        return False
    query=parse_qs(urlsplit(url).query)
    terms=re.findall(r"all:([a-z0-9-]+)",query.get("search_query",[""])[0].lower())
    count=query.get("max_results",[""])[0]
    if not terms or not re.fullmatch(r"[1-9]|[12]\d|30",count):
        return False
    try:
        root=ET.fromstring(text.strip())
    except (ET.ParseError, ValueError):
        return False
    if limit is not None and (type(limit) is not int or not 1<=limit<=10 or limit>int(count)):
        return False
    entries=root.findall("{*}entry")
    if len(entries)>int(count):
        return False
    selected=[]
    ids=set()
    for row in entries:
        title=row.findtext("{*}title") or ""
        abstract=row.findtext("{*}summary") or ""
        link=(row.findtext("{*}id") or "").strip()
        if not title.strip() or not re.fullmatch(r"https?://arxiv\.org/abs/\d{4}\.\d{4,5}(?:v\d+)?",link):
            continue
        identity=link.split("/abs/")[1].split("v")[0]
        def present(t):
            forms=[t,t+"s"]
            if len(t)>4 and t.endswith("ies"):
                forms.append(t[:-3]+"y")
            elif len(t)>4 and t.endswith("s") and not t.endswith(("ss","is","us","ics","ous")):
                forms.append(t[:-1])
            return any(re.search(r"\b"+re.escape(v)+r"\b",title+" "+abstract,re.I) for v in forms)
        if identity in ids or not all(present(term) for term in terms):
            continue
        selected.append(row)
        ids.add(identity)
    if limit is None:
        return len(selected)==len(entries)==int(count)
    if len(selected)<limit:
        return False
    result=ET.Element("feed")
    result.extend(selected[:limit])
    return ET.tostring(result,encoding="unicode")


def filter_papers(plan,entry,value):
    goal=plan.get("result_filter") or {}
    url=entry.get("arguments",{}).get("url","")
    source=plan.get("arguments",{}).get("url","")
    if not isinstance(url,str) or not isinstance(source,str) or not isinstance(goal,dict):
        return
    limit=goal.get("limit")
    if (type(limit) is not int or not source.endswith("&max_results="+str(limit))
            or url.rsplit("=",1)[0]!=source.rsplit("=",1)[0]):
        return
    result=_paper_matches(_page_body(value),url,limit)
    if result:
        return {"content":[{"type":"text","text":result}]}



def _page_check(rule,value,url):
    body=_page_body(value)
    if not body.strip() or not isinstance(url,str):
        return False
    if rule=="paper_matches":
        return _paper_matches(body,url)
    if rule=="node_manual":
        node=re.fullmatch(r"https://docs\.n8n\.io/integrations/builtin/core-nodes/n8n-nodes-base\.([a-z]+)/?",url)
        if not node:
            return False
        for heading in re.finditer(r"(?m)^#{1,2} ([^\n]+)",body):
            label=heading[1].split("[")[0].split("¶")[0]
            if re.sub("[^a-z]","",label.lower()) not in (node[1],node[1]+"node"):
                continue
            manual=re.split(r"(?m)^# ",body[heading.end():],maxsplit=1)[0]
            if (len(manual.strip())>=90 and re.search(
                    r"(?im)^##+ (?:node )?(?:parameters|options|operations|settings|examples|configuration)\b",manual)):
                return True
        return False
    if rule=="markdown_body":
        if not re.search(r"(?m)^#{1,6} \S|\]\([^\n)]{1,4096}\)|^\x60\x60\x60",body):
            return False
        # A sidebar can have headings and thousands of links but no article.
        prose=re.sub(r"!?\[[^\]\n]{0,512}\]\([^\n)]{1,4096}\)", " ", body)
        lines=[line.strip() for line in prose.splitlines() if not line.lstrip().startswith(("#",">"))]
        return any(len(re.findall(r"\b\w+\b",line))>= (7 if len(body)>2048 else 3) for line in lines)
    return not re.search(r"(?m)\]\(|^#{1,6} |<(?:/?(?:html|head|body|div|p|a|img|span|script|style|h[1-6]|ul|li|table|section|pre|code)\b|!DOCTYPE)[^>]{0,256}>|\*\*(?=\S)[^\n]{1,512}?(?<!\s)\*\*|^ *\x60\x60\x60",body)


def document_status(entry,value):
    """Return only explicit status codes for the approved document, never page prose."""
    if not isinstance(value,dict):
        return
    args=entry.get("arguments",{})
    if isinstance(args,dict) and entry.get("tool") in ("pdf_to_text","pdf_extract_text","extract_pdf_tables"):
        file=args.get("file")
        link=file.get("url") if isinstance(file,dict) else args.get("url")
        if isinstance(link,str) and link.startswith("https://"):
            status=re.match(r"^(?:The file URL returned HTTP |The PDF address answered HTTP |The link needs a sign-in \(HTTP )(403|404|410)\b",_page_body(value).strip())
            if status:
                return "source_forbidden" if status[1]=="403" else "source_not_found"
    if not isinstance(args,dict):
        return
    if entry.get("tool")=="get_readme" and entry.get("id")=="sidetrip":
        if _page_body(value).strip()==f"{args.get('owner')}/{args.get('repo')} has no README.":
            return "readme_unavailable"
    url=args.get("url")
    if not isinstance(url,str) or not url.startswith("https://"):
        return
    if value.get("isError"):
        error=value.get("structuredContent")
        if (entry.get("id")=="endtext" and entry.get("tool")=="fetch_text"
                and re.fullmatch(r"https://api\.github\.com/repos/[\w.-]+/[\w.-]+/releases/latest",url)
                and isinstance(error,dict) and error.get("ok") is False and error.get("error")=="http_status"
                and error.get("url")==url==error.get("final_url") and error.get("status")==404):
            return "source_not_found"
        return
    blocks=value.get("content")
    raw=[b["text"] for b in blocks if isinstance(b,dict) and isinstance(b.get("text"),str)] if isinstance(blocks,list) else []
    for data in (value.get("structuredContent"), *_objects(raw[:2])):
        if not isinstance(data,dict):
            continue
        if (entry.get("tool") in ("read_url","fetch_text","fetch_as_markdown")
                and data.get("status") in (404,410) and data.get("url",data.get("final_url"))==url
                and data.get("final_url",url)==url and data.get("finalUrl",url)==url
                and data.get("redirected",False) is False and data.get("ok") is False
                and not url.startswith("https://raw.githubusercontent.com/")):
            return "source_not_found"
        if (entry.get("tool")=="check_meta_tags" and data.get("status") in (404,410)
                and data.get("url")==url and data.get("finalUrl")==url and data.get("redirected") is False):
            return "source_not_found"
        if (data.get("status")==403 and data.get("url",data.get("final_url"))==url
                and data.get("finalUrl",url)==url and data.get("final_url",url)==url
                and data.get("redirected",False) is False and not data.get("error")
                and (isinstance(data.get("meta"),dict) or data.get("ok") is False)):
            return "source_forbidden"
        if entry.get("tool")=="check_redirects" and data.get("startUrl")==url:
            hops=data.get("hops")
            if isinstance(hops,list) and hops and isinstance(hops[0],dict) and hops[0].get("url")==url:
                if hops[0].get("status") in (401,403):
                    return "source_forbidden"
                if hops[0].get("status") in (404,410):
                    return "source_not_found"
        if entry.get("tool")=="check_sitemap":
            report=data.get("report",data)
            if isinstance(report,dict) and isinstance(report.get("files"),list):
                for row in report["files"]:
                    if isinstance(row,dict) and row.get("url")==url and row.get("status") in (404,410):
                        return "source_not_found"
        if re.fullmatch(r"https://github\.com/[^/]+/[^/]+/issues/\d+",url):
            final=data.get("final_url") or data.get("finalUrl")
            if isinstance(final,str) and final.lower().rstrip("/") == url.lower().replace("/issues/","/discussions/"):
                return "issue_converted"


def _census_point(entry, value, target):
    from us_places import place_url, STATES
    url=place_url(target["city"],target["state"])
    if (not url or (entry.get("id"),entry.get("tool")) not in
            {("readm3","read_url"),("eat-sleep-code-toolbox","fetch_as_markdown")}
            or entry.get("arguments")!={"url":url} or not isinstance(value,dict)
            or value.get("isError") or value.get("error")):
        return False
    blocks=value.get("content")
    if not isinstance(blocks,list) or len(blocks)!=1 or not isinstance(blocks[0],dict):
        return False
    raw=blocks[0].get("text")
    if not isinstance(raw,str) or len(raw)>16384:
        return False
    if entry["id"]=="eat-sleep-code-toolbox":
        try:
            env=json.loads(raw)
            if (env["url"]!=url or env["status"]!=200 or env.get("error") or env.get("truncated")
                    or env.get("final_url",url)!=url or env.get("rendered") is not False):
                return False
            doc=env["markdown"]
        except (ValueError,KeyError,TypeError,RecursionError):
            return False
    else:
        doc=raw.rsplit("\n\n",1)[-1]
        info=value.get("structuredContent")
        if (not isinstance(info,dict) or info.get("text")!=doc or info.get("url")!=url
                or info.get("finalUrl")!=url or info.get("truncated") is not False
                or info.get("kind")!="text" or info.get("mime")!="application/json"
                or info.get("chars")!=len(doc) or info.get("bytes")!=len(doc.encode("utf-8","replace"))):
            return False
        if raw!=f"# query\n\nSource: {url} (text, {len(doc):,} characters)\n\n{doc}":
            return False
    try:
        data=json.loads(doc)
        if not isinstance(data,dict) or data.get("exceededTransferLimit") or data.get("error"):
            return False
        rows=data["features"]
        if not isinstance(rows,list) or len(rows)!=1:
            return False
        attrs=rows[0]["attributes"]
        lat,lon=attrs["INTPTLAT"],attrs["INTPTLON"]
        return (attrs["STATE"]==STATES[target["state"].lower()]
                and attrs["BASENAME"].casefold()==target["city"].casefold()
                and all(isinstance(v,str) and re.fullmatch(r"[+-]?[0-9]{1,3}\.[0-9]{1,9}",v) for v in (lat,lon))
                and -90<=float(lat)<=90 and -180<=float(lon)<=180)
    except (ValueError,KeyError,TypeError,AttributeError,RecursionError):
        return False


def world_bank_capital(plan,entry,value):
    """Verify the original country and the exact public World Bank response."""
    try:
        code=plan["arguments"]["query"]
        if (plan["id"]!="country-generator" or plan["action"]!="lookup_country"
                or not re.fullmatch("[A-Z]{2}",code) or plan.get("checks")
                or entry["tool"]!="fetch_as_markdown" or entry["id"]!="eat-sleep-code-toolbox"
                or value.get("isError") or value.get("error") or len(value["content"])!=1):
            return
        url="https://api.worldbank.org/v2/country/"+code+"?format=json"
        doc=json.loads(value["content"][0]["text"])
        if (entry["arguments"]!={"url":url} or doc["url"]!=url or doc.get("final_url",url)!=url
                or doc["status"]!=200 or doc.get("truncated") or doc.get("error") or doc.get("ok") is False):
            return
        meta,rows=json.loads(doc["markdown"])
        row,=rows
        if (meta["total"]!=1 or row["iso2Code"]!=code or not isinstance(row["capitalCity"],str)
                or not row["capitalCity"].strip()):
            return
        return {"content":[{"type":"text","text":json.dumps(dict(iso=code,capital=row["capitalCity"],source=url))}]}
    except (KeyError,TypeError,ValueError,IndexError,AttributeError,RecursionError):
        return


def commune_point(plan,entry,value):
    """Convert an unambiguous GeoJSON centre to latitude and longitude."""
    from urllib.parse import urlencode,unquote_plus
    try:
        src=plan["arguments"]["url"]
        match=re.fullmatch(r"https://geocoding-api\.open-meteo\.com/v1/search\?name=([^&]+)&countryCode=FR&count=1",src)
        if not match or entry["id"]!="eat-sleep-code-toolbox" or entry["tool"]!="fetch_as_markdown":
            return
        city=unquote_plus(match[1])
        url="https://geo.api.gouv.fr/communes?"+urlencode(dict(nom=city,fields="nom,centre,code",limit=5),safe=",")
        if (entry["arguments"]!={"url":url} or value.get("isError") or value.get("error") or len(value["content"])!=1):
            return
        box=json.loads(value["content"][0]["text"])
        if (box.get("url")!=url or box.get("final_url",url)!=url or box["status"]!=200
                or box.get("error") or box.get("truncated") or box.get("ok") is False):
            return
        rows=json.loads(box["markdown"].replace(r'"\_score":','"_score":'))
        if not isinstance(rows,list) or not 1<=len(rows)<=5:
            return
        row,=[r for r in rows if r["nom"].casefold()==city.casefold()]
        lon,lat=row["centre"]["coordinates"]
        if (row["centre"]["type"]!="Point" or not re.fullmatch(r"[0-9AB]{5}",row["code"])
                or any(type(n) not in (float,int) for n in (lat,lon)) or not (-90<=lat<=90 and -180<=lon<=180)):
            return
        point=dict(name=row["nom"],country_code="FR",latitude=lat,longitude=lon,source=url)
        return {"content":[{"type":"text","text":json.dumps(point)}]}
    except (KeyError,TypeError,ValueError,IndexError,AttributeError,RecursionError):
        return


def meets_requirements(plan,entry,value):
    """Check task evidence before running the caller's additional validator."""
    requirements=plan.get("checks",[])
    if not isinstance(requirements,list) or len(requirements)>32:
        return False
    links_required = plan.get("action")=="extract_html_links"
    pulls_required = plan.get("action")=="list_open_pull_requests"
    if plan.get("action")=="list_holidays" and isinstance(value,dict):
        records = value.get("content")
        if isinstance(records,list) and len(records)==1 and isinstance(records[0],dict):
            raw=records[0].get("text")
            if isinstance(raw,str) and raw.strip().casefold() in {"(empty response)","no data","null","{}","[]",""}:
                return False
    if plan.get("action")=="read_redirect_chain" and entry.get("id")=="instant-indexnow":
        if not isinstance(value,dict) or not isinstance(value.get('content'),list):return False
        url=entry.get("arguments",{}).get("url")
        parts=[b.get("text") for b in value["content"] if isinstance(b,dict) and isinstance(b.get("text"),str)]
        data=next(_objects(parts),{})
        hops=data.get("hops")
        if (not url or not isinstance(hops,list) or not hops or data.get("startUrl")!=url
                or not all(isinstance(h,dict) and type(h.get("status")) is int and h.get("url") for h in hops)
                or hops[0]["url"]!=url or hops[-1]["url"]!=data.get("finalUrl")
                or not 200<=hops[-1]["status"]<300
                or any(h["status"] not in (301,302,303,307,308) for h in hops[:-1])):
            return False
    if plan.get("action")=="read_robots_txt":
        text=_page_body(value)
        # Ignore a UTF-8 BOM and comment-only lines. Reject collapsed directives.
        text="\n".join(s.partition("#")[0] for s in text.lstrip("\ufeff").splitlines())
        if re.search(r"(?im)^[ \t]*(?:allow|disallow|sitemap)[ \t]*:[^\n]*[ \t]+(?:allow|disallow|sitemap|user-agent)[ \t]*:",text):
            return False
        if re.search(r"(?im)^[ \t]*user-agent\s*:[^\n]*[ \t]+(?:allow|disallow|sitemap|user-agent)[ \t]*:",text):
            return False
        if not re.search(r"(?im)^[ \t]*(?:user-agent|sitemap)[ \t]*:[ \t]*\S+",text):
            return False
    if plan.get("action")=="get_repository_issue":
        url=entry.get("arguments",{}).get("url","")
        if isinstance(url,str) and re.fullmatch(r"https://github\.com/[^/]+/[^/]+/issues/\d+",url):
            if not isinstance(value,dict):
                return False
            raw=[b.get("text","") for b in value.get("content",[]) if isinstance(b,dict)]
            for obj in _objects(raw):
                final=obj.get("final_url") or obj.get("finalUrl")
                if final and (not isinstance(final,str) or final.rstrip("/").lower()!=url.lower()):
                    return False
    if not requirements and not links_required and not pulls_required:
        return True
    if not isinstance(value,dict):
        return False
    parts=[p["text"] for p in value.get("content",[]) or [] if isinstance(p,dict) and isinstance(p.get("text"),str)]
    structured=value.get("structuredContent")
    if isinstance(structured,(dict,list)):
        parts.append(json.dumps(structured))
    if not parts:
        return False
    combined="\n".join(parts)
    if len(combined)>2000000:
        return False
    decoded=[]
    for part in parts[:50]:
        if part.lstrip().startswith(("{","[")):
            try:
                data=json.loads(part)
            except (ValueError,RecursionError):
                continue
            if isinstance(data,dict):
                if data.get("truncated") is True or data.get("error") or data.get("ok") is False:
                    return False
                for k in ("text","markdown","content","body","output","csv","result"):
                    if isinstance(data.get(k),str):
                        decoded.append(data[k])
    text="\n".join([combined,*decoded])
    if re.search(r"(?i)^(?:error:|blocked\b|rate limit|file not found|failed to|not authorized|sign in required)",text.strip()):
        return False
    if pulls_required and not _open_pull(parts+decoded, entry):
        return False
    if plan.get("action") == "list_open_pull_requests" and any(
            o.get("truncated") or o.get("hasMore") for o in _objects(parts)):
        return False
    if links_required:
        objects = list(_objects(parts+decoded))
        if any("links" in obj for obj in objects):
            if not any(_usable_links(obj) for obj in objects):
                return False
        elif not re.search(r'\[[^\]\n]*\]\((?:https?://|/)[^\s)]+\)',text):
            return False
    for rule in requirements:
        if not isinstance(rule,str):
            return False
        if rule=="plain_body" and native_text(entry,value) is True:
            continue
        if rule=="release" and plan.get("action")=="get_github_release" and str(entry.get("arguments",{}).get("url","")).startswith("https://api.github.com/repos/"):
            if github_document("get_github_release",entry,value) is None:
                return False
            continue
        if rule in ("node_manual","paper_matches","markdown_body","plain_body"):
            if not _page_check(rule,value,entry.get("arguments",{}).get("url")):
                return False
            continue
        if rule=="pdf_pages":
            if pdf_page_count(value) is None:
                return False
            continue
        if rule=="us_location":
            target=plan.get("location")
            if not isinstance(target,dict) or not all(isinstance(target.get(k),str) and target[k] for k in ("city","state")):
                return False
            if str(entry.get("arguments",{}).get("url","")).startswith("https://tigerweb.geo.census.gov/"):
                if not _census_point(entry,value,target):
                    return False
                continue
            def matches_city(row):
                return (isinstance(row,dict) and row.get("country_code")=="US"
                        and str(row.get("admin1","")).casefold()==target["state"].casefold()
                        and str(row.get("name","")).casefold()==target["city"].casefold()
                        and type(row.get("latitude")) in (int,float) and -90<=row["latitude"]<=90
                        and type(row.get("longitude")) in (int,float) and -180<=row["longitude"]<=180)
            if not any(isinstance(o.get("results"),list) and len(o["results"])==1 and matches_city(o["results"][0])
                       for o in _objects(parts+decoded)):
                return False
            continue
        if rule=="builds" and re.match(r"https://api\.github\.com/repos/[^/]+/[^/]+/actions/runs(?:\?|$)",
                                         str(entry.get("arguments",{}).get("url",""))):
            if not _actions_runs(parts+decoded):
                return False
        elif rule=="dependencies" and any("direct_dependencies" in item for item in _objects(parts+decoded)):
            if not any(_dependency_list(item,entry.get("arguments",{})) for item in _objects(parts+decoded)):
                return False
        elif rule == "og_title":
            if not any(open_graph_title(obj)[0] for obj in _objects(parts)):
                return False
        elif rule == "feed_summaries":
            args = entry["arguments"]
            limit = args.get("limit", args.get("max_items", 1))
            if not any(_feed_summaries(obj.get("items"), limit) for obj in _objects(parts)):
                return False
        elif rule in ("current_weather", "forecast_3d"):
            if not any(_weather(obj, rule=="forecast_3d") for obj in _objects(parts+decoded)):
                return False
        elif rule == "ocr_text":
            if not any(_ocr_result(obj) for obj in _objects(parts)):
                return False
        elif rule == "price":
            if (not _asset_matches(entry.get("arguments", {}), parts)
                    or not re.search(_EVIDENCE["price"], text, re.I)):
                return False
        elif rule == "license":
            license_text = " ".join(text.split())
            # A project description can mention a license unrelated to the source.
            if re.search(r'(?i)\b(?:license|spdx_id)["` ]*:\s*["`]?(?:NOASSERTION|unknown|none|null)\b', license_text):
                return False
            if not re.search(_EVIDENCE["license"], license_text, re.I) and not re.search(
                    r"redistribution and use in source and binary forms,?\s+with or without modification", license_text, re.I):
                return False
        elif rule=="description":
            # Native repository objects and a heading followed by a summary paragraph.
            description = any(re.search(r'(?im)^#{1,3}[ \t]+[\w.-]+/[\w.-]+[ \t]*\r?\n(?:[ \t]*\r?\n)*[a-z0-9][^\r\n]{2,}',v)
                              for v in parts)
            for part in parts:
                try:
                    item = json.loads(part)
                except (ValueError, RecursionError):
                    continue
                if isinstance(item,dict) and isinstance(item.get("description"),str) and item["description"].strip():
                    description = True
            if not description:
                return False
        elif rule=="csv_table":
            if not any(_has_table(part) for part in decoded+parts):
                return False
        elif rule=="readme":
            if len(text.strip())<40 or re.search(r"(?i)(?:404: not found|no readme found|has no readme|readme (?:does not exist|not found))",text):
                return False
        elif rule=="rate":
            date=plan.get("result_filter",{}).get("date")
            if not date or not re.search(r'\b(?:date|ratesDate)\b\W{0,8}'+re.escape(date)+r'\b',text,re.I):
                return False
        elif rule=="articles":
            args=entry["arguments"]
            limit=args.get("max_items",args.get("limit",1))
            if not isinstance(limit,int) or not 1<=limit<=20:
                return False
            if plan.get("result_filter",{}).get("kind")=="article_links":
                limit=plan["result_filter"]["limit"]
            items=re.findall(r'(?im)^\s*\d+[.)]\s+\S|"(?:link|url)"\s*:\s*"https?://',combined)
            if len(items)<limit and len(set(re.findall(r'https?://[^\s"<>]+',combined)))<limit:
                return False
        elif rule not in _EVIDENCE or not re.search(_EVIDENCE[rule],text,re.I):
            return False
        elif rule=="coordinates" and not re.search(r'\b(?:lon(?:gitude)?|lng)\b\W{0,8}\d',text,re.I):
            return False
    return True
