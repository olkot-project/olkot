from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re
import unittest
from unittest.mock import Mock, patch

import mcp_stdio
from recovery import host, replacement, recover_read, ReadFailure


class Recovery(unittest.TestCase):
    def setUp(self):
        now = datetime.now(timezone.utc).isoformat()
        self.plan = dict(id="first", endpoint="https://first.example/mcp", tool="csv",
                         arguments={"csv":"a,b"}, checked_at=now, action="parse_csv",
                         fallback=dict(id="second", tool="parse", arguments={"text":"a,b"},
                                       endpoint="https://second.example/mcp", checked_at=now,
                                       dependency="independent"))
        self.failure = dict(failed_id="first", failed_endpoint=self.plan["endpoint"], failure="unavailable")

    def choose(self, **changes):
        return replacement(self.plan, "parse_csv", **{**self.failure, **changes})

    def test_provider_or_host_is_enough_to_exclude(self):
        self.assertEqual(self.choose(failed_id="alias")["id"], "second")
        self.assertEqual(self.choose(failed_endpoint="https://alias.example/mcp")["id"], "second")
        self.assertEqual(self.choose(failed_id="other", failed_endpoint="https://other.example/mcp")["id"], "first")
        self.plan["fallback"]["endpoint"] = "https://FIRST.example.:443/other"
        self.assertIsNone(self.choose())

    def test_source_failure_requires_known_pair(self):
        self.assertEqual(self.choose(failure="source_unavailable")["id"], "second")
        self.assertIsNone(self.choose(failure="source_unavailable", failed_endpoint="https://first.example/other"))
        self.plan["fallback"]["dependency"] = "shared_source"
        self.assertIsNone(self.choose(failure="source_unavailable"))
        self.assertEqual(self.choose()["id"], "second")

    def test_invalid_plan(self):
        for k, v in (("action","wrong"), ("checked_at", (datetime.now(timezone.utc)-timedelta(days=2)).isoformat()),
                     ("arguments", None), ("tool", ""), ("id","first"), ("endpoint","http://provider.example")):
            self.assertIsNone(replacement(dict(self.plan, fallback=dict(self.plan["fallback"], **{k:v})),
                                          "parse_csv", **self.failure))
        for value in (None,"https://127.0.0.1","https://example.local","https://user@host.example",
                      "https://service.example:8000","https://host.example?key=a","https://[::1]"):
            self.assertIsNone(host(value))

    @patch("recovery.search_call")
    def test_host_controls_execution(self, search):
        finish = Mock()
        search.return_value = self.plan, finish
        transport = Mock(return_value=7)
        result = recover_read("Convert public CSV", "parse_csv", transport, **self.failure,
                              approve=lambda op,e: op=="parse_csv" and e["arguments"]=={"text":"a,b"},
                              validate=lambda entry,value: value==7)
        self.assertEqual(result, ("second",7))
        search.assert_called_once_with("Convert public CSV", share_execution=False)
        transport.assert_called_once()
        self.assertEqual(transport.call_args.args[0]["id"], "second")
        finish.assert_called_once()

    @patch("recovery.search_call")
    def test_refusal_and_validation(self, search):
        finish = Mock()
        search.return_value = self.plan, finish
        invoke = Mock(return_value=7)
        for reason in ("auth_required","rate_limited","payment","source_forbidden"):
            with self.assertRaises((ReadFailure,ValueError)):
                recover_read("Convert CSV","parse_csv",invoke,**dict(self.failure,failure=reason),
                             approve=lambda *_:True,validate=lambda *_:True)
        search.assert_not_called()
        for approved in (False, True):
            with self.assertRaises(ReadFailure):
                recover_read("Convert CSV","parse_csv",invoke,**self.failure,
                             approve=lambda *_:approved,validate=lambda *_:False)
        invoke.assert_called_once()
        finish.assert_not_called()

    def test_templates(self):
        root = Path(__file__).parent / "integrations/recovery"
        recipes = json.loads((root/"recipes.json").read_text())
        files = json.loads((root/"workflows.json").read_text())
        keys = set(recipes)
        for r in files:
            path = root/r["file"]
            keys.add("n8n-"+path.stem)
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),r["sha256"])
            workflow = json.loads(path.read_text())
            self.assertFalse(workflow.get("active"))
            self.assertFalse(any("credentials" in n for n in workflow["nodes"]))
            urls = [n["parameters"]["url"] for n in workflow["nodes"] if "url" in n["parameters"]]
            self.assertEqual(urls, ["https://olkot.com/api/v1/search"])
        for row in recipes.values():
            if "file" in row:
                raw = (root/row["file"]).read_text()
                obj = json.loads(re.search(r"```json\n(.*?)\n```", raw, re.S)[1])
                mcp_stdio.validate(obj, mcp_stdio.SCHEMAS["search_resources"])
                self.assertEqual(obj["q"],row["task"])
                self.assertEqual(obj["mode"],"call")
        self.assertEqual(len(keys),20)
        self.assertEqual(keys,set(mcp_stdio.RECOVERY_TEMPLATES))
