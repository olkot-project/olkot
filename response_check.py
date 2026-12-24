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
