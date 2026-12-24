"""Offline integration checks for the portable OLKOT adapter."""

import json
import os
import tempfile
import sqlite3
from datetime import date
from contextlib import closing
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import mcp_stdio

ROOT = Path(__file__).resolve().parent


class AgentTests(unittest.TestCase):
    def test_english_task_example(self):
        query = "Get the weather forecast for Tokyo tomorrow"
        for filename in ("README.md", "SKILL.md"):
            instructions = (ROOT / filename).read_text(encoding="utf-8")
            self.assertIn(query, instructions)
            self.assertIn("English", instructions)

    def test_ready_filter(self):
        args = {"q": "Find icons", "ready_only": True, "protocol": "MCP", "mode": "brief"}
        schema = mcp_stdio.SCHEMAS["search_resources"]
        mcp_stdio.validate(args, schema)
        with self.assertRaises(ValueError):
            mcp_stdio.validate(dict(args, ready_only="true"), schema)

    @patch("mcp_stdio.http.client.HTTPSConnection")
    def test_empty_result_keeps_reason_without_relaxing_access(self, connect):
        response = connect.return_value.getresponse.return_value.__enter__.return_value
        response.status = 200
        args = {"q": "phone appointment booking", "protocol": "MCP", "ready_only": True, "mode": "brief"}
        for reason in ("no_match", "no_public_read", "requirements_not_met", "no_verified_route", "end_of_results"):
            response.read.return_value = json.dumps({"id": None, "reason": reason}).encode()
            request = connect.return_value.request
            request.reset_mock()
            result = mcp_stdio.call(None, "search_resources", args)
            self.assertFalse(result["isError"])
            self.assertEqual(json.loads(result["content"][0]["text"]), {"id": None, "reason": reason})
            request.assert_called_once()
            self.assertEqual(json.loads(request.call_args.args[2]), args)
            for file in ("SKILL.md", "README.md"):
                self.assertIn(reason, (ROOT / file).read_text(encoding="utf-8"))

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
        guidance = replies[1]["result"].get("instructions", "")
        self.assertIn("English", guidance)
        self.assertIn("ready_only=true", guidance)
        tools = replies[2]["result"]["tools"]
        self.assertEqual(tools, json.loads((ROOT / "tools.json").read_text(encoding="utf-8")))
        self.assertEqual(
            [t["name"] for t in tools], ["search_resources", "get_resource", "convert_docs", "rate_search", "list_changes"]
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
            ("list_changes", {"since":"now"}, "GET", "/api/v1/changes?since=now"),
            ("rate_search", {"token": "1234567890abcdef12345678", "rating": "helpful"}, "POST", "/api/v1/feedback"),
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

    @patch("mcp_stdio.http.client.HTTPConnection")
    @patch("mcp_stdio.http.client.HTTPSConnection")
    def test_invalid_arguments_never_leave_adapter(self, https, http):
        marker = "not-a-real-secret"
        for name, args in (
            ("search_resources", {"api_key": marker}),
            ("get_resource", {"id": "resend", "token": marker}),
            ("convert_docs", {"url": "https://example.org/docs", "headers": {"token": marker}}),
            ("search_resources", {"profile": {"authorization": marker}}),
            ("search_resources", {"requirements": {"api_key": marker}}),
            ("search_resources", {"profile": {"api_key_required": marker}}),
            ("search_resources", {"requirements": {"api_key_required": marker}}),
            ("search_resources", {"profile": {"protocols": [{"token": marker}]}}),
            ("search_resources", {"q": "Bearer " + marker}),
            ("search_resources", {"profile": {"protocols": ["sk-" + marker]}}),
            ("get_resource", {"id": "resend", "fields": [marker]}),
            ("get_resource", {"id": "resend", "alternatives": marker}),
            ("convert_docs", {"url": "https://example.org/docs?key=" + marker}),
            ("convert_docs", {"url": "https://user:" + marker + "@example.org/"}),
        ):
            with self.subTest(name=name, fields=list(args)):
                message = dict(
                    jsonrpc="2.0", id=1, method="tools/call", params={"name": name, "arguments": args}
                )
                result = mcp_stdio.rpc(message, 8765, True, "https://example.org")
                self.assertEqual(result["error"]["code"], -32602)
                self.assertNotIn(marker, json.dumps(result))
        https.assert_not_called()
        http.assert_not_called()

    @patch("mcp_stdio.http.client.HTTPSConnection")
    def test_valid_capabilities_and_response_bound(self, connect):
        args = {
            "q": "weather no API key",
            "profile": {"protocols": ["REST"], "api_key_required": True},
            "requirements": {"account_required": False},
        }
        response = connect.return_value.getresponse.return_value.__enter__.return_value
        response.status = 200
        for n in (mcp_stdio.MAX_RESPONSE, mcp_stdio.MAX_RESPONSE + 1):
            response.read.return_value = b"{}".ljust(n)
            out = mcp_stdio.call(None, "search_resources", args, base_url="https://example.org")
            response.read.assert_called_with(mcp_stdio.MAX_RESPONSE + 1)
            self.assertEqual(json.loads(connect.return_value.request.call_args.args[2]), args)
            self.assertEqual(out["isError"], n > mcp_stdio.MAX_RESPONSE)
            if out["isError"]:
                self.assertEqual(json.loads(out["content"][0]["text"]), {"error": "TOO_LARGE"})

    def test_oversize_frame_is_drained_before_next_request(self):
        ping = '{"jsonrpc":"2.0","method":"ping","id":7}'
        oversized = " " * (3 * (mcp_stdio.MAX_LINE + 1)) + ping
        script = ping.ljust(mcp_stdio.MAX_LINE - 1) + "\n" + oversized + "\n" + ping + "\n" + oversized
        process = subprocess.run(
            [sys.executable, "-B", "-S", str(ROOT / "mcp_stdio.py")],
            input=script,
            text=True,
            capture_output=True,
            check=True,
            timeout=10,
        )
        replies = [json.loads(line) for line in process.stdout.splitlines()]
        self.assertEqual([r["id"] for r in replies], [7, None, 7, None])
        for reply in replies[1::2]:
            self.assertIn("error", reply)


class HostedContract(unittest.TestCase):
    def test_task_discovery_copy(self):
        manifest = json.loads((ROOT / "server.json").read_text())
        response = mcp_stdio.rpc({"id": 1, "jsonrpc": "2.0", "method": "initialize"}, 0, False)
        self.assertEqual(response["result"]["serverInfo"]["version"], manifest["version"])
        self.assertLessEqual(len(manifest["description"]), 100)
        for filename in ("README.md", "SKILL.md"):
            copy = (ROOT / filename).read_text().lower()
            for term in ("find apis", "mcp tools", "api discovery", "find an api without a key"):
                self.assertIn(term, copy)

    def test_server_metadata_and_brief_mode(self):
        server = json.loads((ROOT / "server.json").read_text())
        extension = json.loads((ROOT / "gemini-extension.json").read_text())
        self.assertEqual(server["remotes"], [{"type": "streamable-http", "url": "https://olkot.com/mcp"}])
        self.assertEqual(extension["mcpServers"]["olkot"]["httpUrl"], server["remotes"][0]["url"])
        self.assertEqual(extension["version"], server["version"])
        tools = {tool["name"]: tool["inputSchema"] for tool in json.loads((ROOT / "tools.json").read_text())}
        self.assertIn("brief", tools["search_resources"]["properties"]["mode"]["enum"])
        self.assertNotIn("brief", tools["get_resource"]["properties"]["mode"]["enum"])


class ReturnTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        for context in (patch("mcp_stdio.Path.home", return_value=self.home), patch.dict(os.environ, {}, clear=True)):
            context.start()
            self.addCleanup(context.stop)
        self.file = self.home/".olkot"/"activity.db"

    @patch("mcp_stdio.http.client.HTTPSConnection")
    def test_voluntary_categories_and_local_state(self, conn):
        response = conn.return_value.getresponse.return_value.__enter__.return_value
        args = {"q":"nonidentifying sample","mode":"brief"}
        def ask(day, body=b'{"id":"item","action":"search_jobs"}', status=200, url=None, query=None):
            response.status = status
            response.read.return_value = body
            with patch("mcp_stdio.utc_day",return_value=date.fromisoformat(day)):
                result = mcp_stdio.call(None, "search_resources", query or args, url)
                self.assertEqual(result["isError"],status>=400)
            return conn.return_value.request.call_args.args[3].get("OLKOT-Activity")

        self.assertIsNone(ask("2026-12-01"))
        self.assertFalse(self.file.exists())
        os.environ["OLKOT_REPORT_RETURNS"]="1"
        self.assertIsNone(ask("2026-12-02",url="https://example.org"))
        self.assertIsNone(ask("2026-12-02",query={"q":"news","cursor":"next"}))
        with patch.dict(os.environ, {"OLKOT_TEST_CLIENT":"1"}):
            self.assertIsNone(ask("2026-12-02"))
        self.assertFalse(self.file.exists())
        self.assertEqual(ask("2026-12-02", b'{"id":null}'),"first")
        self.assertEqual(ask("2026-12-02", b'{}',429),"first")
        self.assertEqual(ask("2026-12-02"),"first")
        self.assertIsNone(ask("2026-12-02"))
        self.assertEqual(ask("2026-12-09",b'{"results":[{"id":"item"}]}'),"d1-7")
        self.assertIsNone(ask("2026-12-08"))
        self.assertEqual(ask("2026-12-17"),"d8-30")
        self.assertEqual(ask("2027-01-17"),"later")
        with closing(sqlite3.connect(self.file)) as db:
            self.assertEqual(db.execute("SELECT * FROM activity").fetchall(), [(1,"2027-01-17")])
            db.execute("BEGIN IMMEDIATE")
            self.assertIsNone(ask("2027-01-18"))
        os.environ["OLKOT_REPORT_RETURNS"]="0"
        self.assertIsNone(ask("2027-01-19"))
        self.assertNotIn(b"nonidentifying",self.file.read_bytes())

    @patch("mcp_stdio.http.client.HTTPSConnection")
    def test_invalid_day_does_not_interrupt_search(self, conn):
        os.environ["OLKOT_REPORT_RETURNS"] = "1"
        self.file.parent.mkdir()
        with closing(sqlite3.connect(self.file)) as db:
            db.execute("CREATE TABLE activity (id INTEGER PRIMARY KEY, day TEXT NOT NULL)")
            db.execute("INSERT INTO activity VALUES(1, ?)", (b"invalid",))
            db.commit()
        response = conn.return_value.getresponse.return_value.__enter__.return_value
        response.status = 200
        response.read.return_value = b'{"results":[{}]}'
        self.assertFalse(mcp_stdio.call(None, "search_resources", {"q":"news"})["isError"])
        self.assertNotIn("OLKOT-Activity", conn.return_value.request.call_args.args[3])

    @patch("mcp_stdio.http.client.HTTPSConnection")
    def test_unwritable_state_does_not_interrupt_search(self,conn):
        os.environ["OLKOT_REPORT_RETURNS"]="1"
        self.file.parent.write_text("leave intact")
        response = conn.return_value.getresponse.return_value.__enter__.return_value
        response.status = 200
        response.read.return_value = b'{"results":[{}]}'
        self.assertFalse(mcp_stdio.call(None,"search_resources",{"q":"news"})["isError"])
        self.assertNotIn("OLKOT-Activity",conn.return_value.request.call_args.args[3])
        self.assertEqual(self.file.parent.read_text(),"leave intact")


if __name__ == "__main__":
    unittest.main()
