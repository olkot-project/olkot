"""Offline integration checks for the portable OLKOT adapter."""

import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import mcp_stdio

ROOT = Path(__file__).resolve().parent


class AgentTests(unittest.TestCase):
    def test_stdio_handshake_and_inventory(self):
        requests = [
            {"id": 1, "method": "tools/list"},
            {"id": 2, "method": "initialize", "params": {"protocolVersion": "2025-11-25"}},
            {"method": "notifications/initialized"},
            {"id": 3, "method": "tools/list"},
            {"id": 4, "method": "tools/call", "params": {"name": "unknown"}},
        ]
        lines = "".join(json.dumps(dict(req, jsonrpc="2.0")) + "\n" for req in requests)
        result = subprocess.run(
            [sys.executable, "-B", "-S", str(ROOT / "mcp_stdio.py")],
            input=lines,
            text=True,
            capture_output=True,
            cwd=ROOT.parent,
            check=True,
            timeout=10,
        )
        replies = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual([r["id"] for r in replies], [1, 2, 3, 4])
        self.assertEqual(replies[0]["error"]["code"], -32002)
        self.assertEqual(replies[1]["result"]["protocolVersion"], "2025-11-25")
        tools = replies[2]["result"]["tools"]
        self.assertEqual(tools, json.loads((ROOT / "tools.json").read_text(encoding="utf-8")))
        self.assertEqual(
            [t["name"] for t in tools], ["search_resources", "get_resource", "convert_docs"]
        )
        self.assertEqual(replies[3]["error"]["code"], -32602)

    @patch("mcp_stdio.http.client.HTTPSConnection")
    def test_tools_and_errors(self, connect):
        response = connect.return_value.getresponse.return_value.__enter__.return_value
        for name, args, method, path in (
            ("search_resources", {"q": "R2"}, "POST", "/api/v1/search"),
            (
                "get_resource",
                {"id": "cloudflare-r2", "fields": ["name", "docs_url"]},
                "GET",
                "/api/v1/resources/cloudflare-r2?fields=name%2Cdocs_url",
            ),
            ("convert_docs", {"url": "https://example.org/docs/"}, "POST", "/api/v1/docs/convert"),
        ):
            with self.subTest(name=name):
                denied = name == "convert_docs"
                response.status = 403 if denied else 200
                response.read.return_value = b'{"error":"SOURCE_NOT_ALLOWED"}' if denied else b"{}"
                output = mcp_stdio.call(None, name, args)
                connect.assert_called_with("olkot.com", timeout=15)
                sent = connect.return_value.request.call_args.args
                self.assertEqual(sent[:2], (method, path))
                if method == "POST":
                    self.assertEqual(json.loads(sent[2]), args)
                self.assertEqual(output["isError"], denied)
                self.assertEqual(output["content"][0]["text"], response.read.return_value.decode())

    def test_origin_validation(self):
        for url in ("http://example.org", "https://user@example.org", "https://example.org/path"):
            with self.assertRaises(ValueError):
                mcp_stdio.https_origin(url)


if __name__ == "__main__":
    unittest.main()
