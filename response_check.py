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


def meets_requirements(plan,entry,value):
    """Check task evidence before running the caller's additional validator."""
    requirements=plan.get("checks",[])
    if not isinstance(requirements,list) or len(requirements)>32:
        return False
    if not requirements:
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
    for rule in requirements:
        if not isinstance(rule,str):
            return False
        if rule == "og_title":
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
            if len(text.strip())<40 or re.search(r"(?i)(?:404: not found|no readme found|readme (?:does not exist|not found))",text):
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
