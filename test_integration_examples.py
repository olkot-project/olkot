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

    def test_discovery_manifest_matches_downloads(self):
        import hashlib
        index = json.loads((HERE / "index.json").read_text())
        self.assertEqual(index["schema_version"],1)
        self.assertEqual({r["action"] for r in index["workflows"]},{"parse_csv","get_package_dependencies"})
        for row in index["workflows"]:
            self.assertRegex(row["file"],r"^n8n-(backup|release)-review\.json$")
            blob=(HERE/row["file"]).read_bytes()
            self.assertEqual(hashlib.sha256(blob).hexdigest(),row["sha256"])
            self.assertIn(row["action"],blob.decode())
            self.assertRegex(row["download"],r"^https://raw\.githubusercontent\.com/olkot-project/olkot/[a-f0-9]{40}/integrations/")
            self.assertTrue(row["download"].endswith("/"+row["file"]))
            self.assertIn(row["download"],(HERE/"README.md").read_text())
        self.assertEqual(set(index["adapters"]),{"openai","langchain","crewai"})
        for name,row in index["adapters"].items():
            self.assertEqual(row["check"],"python -m integrations.check "+name)
            self.assertIn(row["check"],(HERE/"README.md").read_text())


class BatchReview(TestCase):
    def test_manual_review_integrity(self):
        import hashlib
        manifest = json.loads((HERE / "index.json").read_text())["batch_review"]
        raw = (HERE / manifest["file"]).read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), manifest["sha256"])
        workflow = json.loads(raw)
        self.assertFalse(workflow["active"])
        nodes = {n["name"]: n for n in workflow["nodes"]}
        self.assertTrue(all("credentials" not in node for node in nodes.values()))
        self.assertEqual(nodes["Run once"]["type"], "n8n-nodes-base.manualTrigger")
        self.assertEqual(len(workflow["connections"]["Needs dependency review"]["main"]), 2)
        for n in nodes.values():
            p = n["parameters"]
            if n["type"].endswith("httpRequest"):
                self.assertFalse(p["options"]["redirect"]["redirect"]["followRedirects"])
                self.assertTrue(p["headerParameters"]["parameters"][0]["value"].startswith("OLKOT test "))
                if p["method"] == "GET":
                    self.assertTrue(p["url"].startswith("=https://pypi.org/pypi/"))
                else:
                    self.assertEqual(p["url"], "https://olkot.com/api/v1/search")
            if n["type"].endswith(".code"):
                self.assertNotRegex(p["jsCode"], r"fetch\(|require\(|\$env|process\.")

    def test_pinned_downloads_for_batch_and_recovery(self):
        import hashlib
        manifests = [
            (HERE, [json.loads((HERE / "index.json").read_text())["batch_review"]]),
            (HERE / "recovery", json.loads((HERE / "recovery/workflows.json").read_text())),
        ]
        urls = set()
        for folder, rows in manifests:
            guide = (folder / "README.md").read_text()
            for row in rows:
                path = folder / row["file"]
                url = row["download"]
                self.assertRegex(url, r"^https://raw\.githubusercontent\.com/olkot-project/olkot/[a-f0-9]{40}/integrations/")
                self.assertTrue(url.endswith("/integrations/" + path.relative_to(HERE).as_posix()))
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), row["sha256"])
                self.assertIn(f"]({row['file']}) · [Raw JSON]({url})", guide)
                urls.add(url)
        self.assertEqual(len(urls), 9)
