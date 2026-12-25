import json
from pathlib import Path
from unittest import TestCase

from integrations.check import summarize, TASK

HERE = Path(__file__).resolve().parent / "integrations"


class IntegrationExamples(TestCase):
    def test_fail_closed(self):
        route = {"id": "primary", "tool": "convert", "arguments": {"csv": TASK.split("`")[1]}}
        for plan in ({}, route, dict(route, action="parse_csv", arguments={"csv": "other"})):
            with self.assertRaises(ValueError):
                summarize(plan)
        plan = dict(route, action="parse_csv", fallback=route)
        self.assertIsNone(summarize(plan)["backup"])
        plan["fallback"] = dict(route, id="backup")
        self.assertEqual(summarize(plan)["dependency"], "unknown")

    def test_templates(self):
        for name in ("backup", "release"):
            flow = json.loads((HERE / f"n8n-{name}-review.json").read_text())
            self.assertFalse(flow["active"])
            nodes = [n for n in flow["nodes"] if n["type"] != "n8n-nodes-base.stickyNote"]
            self.assertEqual(nodes[0]["type"], "n8n-nodes-base.manualTrigger")
            for left, right in zip(nodes, nodes[1:]):
                self.assertEqual(flow["connections"][left["name"]]["main"][0][0]["node"], right["name"])
            for n in nodes:
                self.assertNotIn("credentials", n)
                self.assertIn(n["type"].split(".")[-1], {"manualTrigger", "set", "httpRequest"})
                if n["type"].endswith("httpRequest"):
                    p = n["parameters"]
                    self.assertFalse(p["options"]["redirect"]["redirect"]["followRedirects"])
                    self.assertEqual(p["headerParameters"]["parameters"][0]["value"], "OLKOT test workflow")
                    if p["method"] == "POST":
                        self.assertEqual(p["url"], "https://olkot.com/api/v1/search")
                    else:
                        self.assertEqual(p["method"], "GET")
                        self.assertTrue(p["url"].startswith("=https://pypi.org/pypi/"))
            if name == "backup":
                self.assertEqual(nodes[1]["parameters"]["assignments"]["assignments"][0]["value"], TASK)
