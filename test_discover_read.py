import json
import os
import unittest
from unittest.mock import patch

import execution_feedback as ef
from test_failover import route


class DiscoverRead(unittest.TestCase):
    def setUp(self):
        self.plan = dict(route("a"), action="read", fallback=route("b"), feedback_token="1"*24)
        self.calls = []
        for key, mocked in [
            ("search", patch.object(ef, "call", side_effect=self.answer)),
            ("send", patch.object(ef, "_post", return_value=True)),
            ("env", patch.dict(os.environ, OLKOT_TEST_CLIENT="0")),
        ]:
            setattr(self, key, mocked.start())
            self.addCleanup(mocked.stop)

    def answer(self, port, method, args):
        return {"content": [{"text": json.dumps(self.plan)}], "isError": False}

    def read(self, allow=("a","b"), **kw):
        def invoke(entry):
            self.calls.append(entry["id"])
            self.assertNotIn("feedback_token", entry)
            return "partial" if entry["id"] == "a" else "complete"
        return ef.discover_read("public task", invoke,
            approve=lambda action, entry: action == "read" and entry["id"] in allow,
            validate=lambda entry, value: value == "complete", **kw)

    def test_default(self):
        self.assertEqual(self.read(), ("b", "complete"))
        self.assertEqual(self.calls, ["a", "b"])
        self.assertEqual(self.search.call_count, 1)
        self.assertNotIn("feedback", self.search.call_args.args[2])
        self.send.assert_not_called()

    def test_opt_in(self):
        self.read(share_execution=True)
        self.send.assert_called_once_with(dict(token="1"*24, service_id="b", execution="verified"))

    def test_decline_and_miss(self):
        with self.assertRaises(ef.ReadFailure):
            self.read(allow=(), share_execution=True)
        self.assertEqual(self.calls, [])
        self.plan = {"id":None, "reason":"missing_input"}
        with self.assertRaises(ef.ReadFailure):
            self.read(share_execution=True)
        self.send.assert_not_called()

    def test_rejected_final_value(self):
        self.plan["fallback"] = None
        with self.assertRaises(ef.ReadFailure):
            self.read(share_execution=True)
        self.send.assert_called_once_with(dict(token="1"*24, service_id="a", execution="bad_result"))

    def test_demo_does_not_report(self):
        os.environ["OLKOT_TEST_CLIENT"] = "1"
        self.read(share_execution=True)
        self.send.assert_not_called()
