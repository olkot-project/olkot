"""Offline checks for the published snapshots, adapter boundary and workflow files."""
import json
from pathlib import Path
import re
from unittest import TestCase
from unittest.mock import patch

import mcp_stdio
from integrations.tools import find_public_tool

ROOT = Path(__file__).resolve().parent
GUIDES = ROOT / "guides"
SAMPLES = ROOT / "integrations"


def data(name):
    return json.loads(name.read_text(encoding="utf-8"))


class PublicGuides(TestCase):
    def test_navigation_and_queries(self):
        tasks = data(GUIDES / "tasks.json")
        self.assertEqual(len(tasks), 50)
        index = (GUIDES / "README.md").read_text()
        for slug, row in tasks.items():
            filename = f"tasks/{slug}.md"
            self.assertIn(filename, index)
            page = (GUIDES / filename).read_text()
            params = json.loads(page.split("```json\n")[1].split("```")[0])
            self.assertEqual(params, row["search"])
            mcp_stdio.validate(params, mcp_stdio.SCHEMAS["search_resources"])
            self.assertEqual(params["mode"], "call")
            self.assertIn(row["action"], page)
            self.assertNotEqual(row["provider"], row["backup"])
        for doc in [*GUIDES.rglob("*.md"), SAMPLES / "README.md"]:
            for url in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
                if not url.startswith("https://"):
                    self.assertTrue((doc.parent / url.split("#")[0]).is_file(), (doc, url))

    def test_collections(self):
        index = data(GUIDES / "collections.json")
        self.assertEqual(index["task_index"], "tasks.json")
        tasks = data(GUIDES / index["task_index"])
        markdown = (GUIDES / "collections.md").read_text()
        for group in index["collections"].values():
            self.assertIn(group["goal"], markdown)
            self.assertTrue(group["tasks"])
            self.assertEqual(len(group["tasks"]), len(set(group["tasks"])))
            for slug in group["tasks"]:
                self.assertIn(f"(tasks/{slug}.md)", markdown)
                self.assertIn(tasks[slug]["action"], markdown)

    def test_complete_collection_coverage(self):
        groups = data(GUIDES / "collections.json")["collections"].values()
        all_tasks = [slug for group in groups for slug in group["tasks"]]
        self.assertCountEqual(all_tasks, list(data(GUIDES / "tasks.json")))
        for group in groups:
            for file in group.get("manual_workflows", []):
                workflow = data(SAMPLES / file)
                self.assertFalse(workflow["active"])
                self.assertIn(f"(../integrations/{file})", (GUIDES / "collections.md").read_text())
                self.assertTrue(any(n["type"].endswith(".manualTrigger") for n in workflow["nodes"]))

    def test_comparisons(self):
        pairs = data(GUIDES / "alternatives.json")
        self.assertEqual(len(pairs), 100)
        providers = data(GUIDES / "keyless.json")
        for rid, rows in pairs.items():
            self.assertTrue((GUIDES / "alternatives" / f"{rid}.md").is_file())
            for row in rows:
                self.assertEqual(rid, row["id"])
                self.assertTrue(row["options"])
                for opt in row["options"]:
                    self.assertNotEqual(rid, opt["id"])
                    self.assertIn(opt["dependency"], ["unknown", "shared_source", "independent"])
                for sample in [row, *row["options"]]:
                    self.assertIn(dict(action=row["action"], scope=row["scope"], tool=sample["tool"],
                                       checked_at=sample["checked_at"]), providers[sample["id"]]["samples"])

    def test_single_request_and_invalid_input(self):
        with patch("integrations.tools.search_call", return_value=({"id": None}, None)) as call:
            for bad in ["", "  ", "x" * 201, "password=example", None]:
                self.assertEqual(json.loads(find_public_tool(bad))["reason"], "invalid_public_task")
            call.assert_not_called()
            self.assertEqual(json.loads(find_public_tool(" public task ")), {"id": None})
            call.assert_called_once_with("public task", share_execution=False)

    def test_manual_workflows(self):
        example = data(GUIDES / "tasks.json")["pypi-version"]["search"]
        n8n = data(SAMPLES / "n8n.json")
        self.assertFalse(n8n["active"])
        trigger, request = n8n["nodes"]
        self.assertEqual(trigger["type"], "n8n-nodes-base.manualTrigger")
        config = request["parameters"]
        make, = data(SAMPLES / "make.json")["flow"]
        for node, body, headers in [(config, "jsonBody", config["headerParameters"]["parameters"]),
                                    (make["mapper"], "data", make["mapper"]["headers"])]:
            self.assertEqual(node["url"], "https://olkot.com/api/v1/search")
            self.assertEqual(node["method"].upper(), "POST")
            self.assertEqual(json.loads(node[body]), example)
            self.assertTrue(headers[0]["value"].startswith("OLKOT test"))
