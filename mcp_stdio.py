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


def call(port, name, args, base_url=None):
    if name == "get_resource":
        args = args.copy()
        rid = args.pop("id", None)
        if not isinstance(rid, str) or not re.fullmatch("[A-Za-z0-9_-]{1,128}", rid):
            raise ValueError
        if "fields" in args:
            if not isinstance(args["fields"], list) or not all(
                isinstance(k, str) for k in args["fields"]
            ):
                raise ValueError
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
            text = response.read().decode()
            json.loads(text)
            return {"content": [{"type": "text", "text": text}], "isError": response.status >= 400}
    except (OSError, http.client.HTTPException, ValueError):
        return {
            "content": [{"type": "text", "text": '{"error":"SOURCE_UNAVAILABLE"}'}],
            "isError": True,
        }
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
    for line in sys.stdin.buffer:
        try:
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
