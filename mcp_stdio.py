"""MCP stdio adapter for the public OLKOT API."""

import argparse
import http.client
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlencode, urlsplit

from origin import https_origin

DEFAULT_ORIGIN = "https://olkot.com"
TOOLS = json.loads(Path(__file__).with_name("tools.json").read_text(encoding="utf-8"))

SCHEMAS = {tool["name"]: tool["inputSchema"] for tool in TOOLS}
MAX_LINE = 64 * 1024
MAX_RESPONSE = 2 * 1024 * 1024
# Catch common pasted credentials even in otherwise valid free-text arguments.
CREDENTIAL = re.compile(
    r"\b(?:api[_-]?key|(?:access[_-]?)?token|authorization|password|secret)\s*[:=]\s*\S+"
    r"|\bbearer\s+[a-z0-9._~+/=-]{8,}|\beyJ[\w-]+\.[\w-]+\.[\w-]+"
    r"|https?://[^/?#\s]+@"
    r"|\b(?:sk-|gh[pousr]_|github_pat_|sk_live_|rk_live_)[a-z0-9_-]{8,}",
    re.I,
)


def validate(value, schema):
    """Check the subset of JSON Schema used by OLKOT before constructing any request."""
    kind = schema["type"]
    if kind == "object":
        props = schema["properties"]
        if not isinstance(value, dict) or value.keys() - props.keys():
            raise ValueError
        if set(schema.get("required", ())) - value.keys():
            raise ValueError
        if "not" in schema and set(schema["not"]["required"]) <= value.keys():
            raise ValueError
        for key, item in value.items():
            validate(item, props[key])
    elif kind == "array":
        if not isinstance(value, list) or len(value) > schema.get("maxItems", MAX_LINE):
            raise ValueError
        for item in value:
            validate(item, schema["items"])
    elif kind == "string":
        if not isinstance(value, str) or CREDENTIAL.search(value):
            raise ValueError
        if not schema.get("minLength", 0) <= len(value) <= schema.get("maxLength", MAX_LINE):
            raise ValueError
        if "enum" in schema and value not in schema["enum"]:
            raise ValueError
        if "pattern" in schema and not re.fullmatch(schema["pattern"], value):
            raise ValueError
        if schema.get("format") == "uri":
            url = urlsplit(value)
            if (
                url.scheme != "https"
                or not url.hostname
                or url.username is not None
                or url.query
                or url.fragment
            ):
                raise ValueError
    elif kind == "integer":
        if type(value) is not int or not schema["minimum"] <= value <= schema["maximum"]:
            raise ValueError
    elif kind != "boolean" or type(value) is not bool:
        raise ValueError


def tool_error(code):
    return {
        "content": [{"type": "text", "text": json.dumps({"error": code}, separators=(",", ":"))}],
        "isError": True,
    }


def call(port, name, args, base_url=None):
    validate(args, SCHEMAS[name])
    if name == "get_resource":
        args = args.copy()
        rid = args.pop("id")
        if "fields" in args:
            args["fields"] = ",".join(args["fields"])
        url = "/api/v1/resources/" + rid
        if args:
            url += "?" + urlencode(args)
        method, body = "GET", None
    else:
        url = {"search_resources": "/api/v1/search", "convert_docs": "/api/v1/docs/convert"}[name]
        method, body = "POST", json.dumps(args, allow_nan=False).encode()
    if port is None and base_url is None:
        base_url = DEFAULT_ORIGIN
    connection = (
        http.client.HTTPSConnection(urlsplit(https_origin(base_url)).netloc, timeout=15)
        if base_url
        else http.client.HTTPConnection("127.0.0.1", port, timeout=15)
    )
    try:
        agent = "OLKOT-MCP/0.1"
        if os.environ.get("OLKOT_TEST_CLIENT") == "1":
            agent += " test"
        connection.request(method, url, body, {"Content-Type": "application/json", "User-Agent": agent})
        with connection.getresponse() as response:
            raw = response.read(MAX_RESPONSE + 1)
            if len(raw) > MAX_RESPONSE:
                return tool_error("TOO_LARGE")
            text = raw.decode()
            json.loads(text)
            return {"content": [{"type": "text", "text": text}], "isError": response.status >= 400}
    except (OSError, http.client.HTTPException, ValueError, RecursionError):
        return tool_error("SOURCE_UNAVAILABLE")
    finally:
        connection.close()


def rpc(message, port, ready, base_url=None):
    if (
        not isinstance(message, dict)
        or message.get("jsonrpc") != "2.0"
        or not isinstance(message.get("method"), str)
    ):
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid request"}}
    method = message["method"]
    if "id" not in message:
        return None
    reply = {"jsonrpc": "2.0", "id": message["id"]}
    params = message.get("params", {})
    if method == "initialize":
        reply["result"] = {
            "protocolVersion": "2025-11-25",
            "serverInfo": {"name": "olkot", "version": "0.1.0"},
            "capabilities": {"tools": {"listChanged": False}},
        }
    elif method == "ping":
        reply["result"] = {}
    elif not ready:
        reply["error"] = {"code": -32002, "message": "Initialize first"}
    elif method == "tools/list":
        reply["result"] = {"tools": TOOLS}
    elif method == "tools/call":
        try:
            if not isinstance(params, dict) or not isinstance(params.get("arguments", {}), dict):
                raise ValueError
            reply["result"] = call(port, params["name"], params.get("arguments", {}), base_url)
        except (ValueError, TypeError, KeyError, RecursionError):
            reply["error"] = {"code": -32602, "message": "Invalid tool or arguments"}
    else:
        reply["error"] = {"code": -32601, "message": "Method not found"}
    return reply


def main():
    parser = argparse.ArgumentParser()
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--port", type=int, help="Use an explicit local OLKOT port on 127.0.0.1")
    target.add_argument(
        "--base-url", type=https_origin, help=f"HTTPS origin (default {DEFAULT_ORIGIN})"
    )
    args = parser.parse_args()
    initialized = ready = False
    stream = sys.stdin.buffer
    while line := stream.readline(MAX_LINE + 1):
        try:
            if len(line) > MAX_LINE:
                # Drain the whole frame. Never parse its tail as another request.
                while line and not line.endswith(b"\n"):
                    line = stream.readline(MAX_LINE + 1)
                raise ValueError
            message = json.loads(line)
            json.dumps(message, allow_nan=False)
            response = rpc(message, args.port, ready, args.base_url)
            if isinstance(message, dict) and message.get("jsonrpc") == "2.0":
                if message.get("method") == "initialize" and "id" in message:
                    initialized = True
                if initialized and message.get("method") == "notifications/initialized":
                    ready = True
        except (ValueError, RecursionError):
            response = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": "Parse error"},
            }
        if response is not None:
            print(json.dumps(response, separators=(",", ":"), allow_nan=False), flush=True)


if __name__ == "__main__":
    main()
