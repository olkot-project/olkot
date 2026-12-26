from unittest import TestCase
from pathlib import Path
import json

class RemoteSetup(TestCase):
    def test_manual_config(self):
        base=Path(__file__).parent/"integrations"
        def load(name):
            return json.loads((base/name).read_text())
        d=load("index.json")["remote_mcp"]
        self.assertFalse(d["automatic_execution"])
        self.assertEqual(d["url"],"https://olkot.com/mcp")
        for app,key in (("vscode","servers"),("claude_code","mcpServers")):
            self.assertEqual(load(d["configurations"][app]),{key:{"olkot":{"type":"http","url":d["url"]}}})
        self.assertEqual(load(d["example"]),dict(name="search_resources",arguments=dict(
            q="List dependencies of the npm package express@4.21.2",mode="call",protocol="MCP",ready_only=True)))

    def test_remote_project_configs(self):
        base = Path(__file__).parent / "integrations"
        remote = json.loads((base / "index.json").read_text())["remote_mcp"]
        configs = remote["configurations"]
        self.assertEqual(json.loads((base / configs["opencode"]).read_text()),
                         {"mcp": {"olkot": {"type": "remote", "url": remote["url"]}}})
        import sys
        if sys.version_info >= (3, 11):
            import tomllib
            config = tomllib.loads((base / configs["codex"]).read_text())
            self.assertEqual(config, {"mcp_servers": {"olkot": {
                "url": remote["url"], "enabled_tools": ["search_resources", "get_resource"]
            }}})

    def test_cursor_and_gemini_discovery(self):
        base = Path(__file__).parent / "integrations"
        remote = json.loads((base / "index.json").read_text())["remote_mcp"]
        url = "https://olkot.com/mcp"
        for client, entry in (
            ("cursor", {"url": url}),
            ("gemini_cli", {"httpUrl": url, "trust": False,
                            "includeTools": ["search_resources", "get_resource"]}),
        ):
            filename = remote["configurations"][client]
            self.assertEqual(json.loads((base / filename).read_text()), {"mcpServers": {"olkot": entry}})
            self.assertIn("(" + filename + ")", (base / "README.md").read_text())
