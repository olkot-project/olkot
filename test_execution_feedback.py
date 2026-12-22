"""Offline tests for the host integration."""
import json
import os
import unittest
from unittest.mock import patch

import execution_feedback as ef

TOKEN = "ad" * 12
PLAN = {"id": "a", "action": "ocr_image", "fallback": {"id": "b"},
        "arguments": {"image": "private"}, "feedback_token": TOKEN}


def reply(plan=PLAN, error=False):
    return {"content": [{"text": json.dumps(plan)}], "isError": error}


class HostTests(unittest.TestCase):
    def setUp(self):
        for name, value in [
            ("search", patch.object(ef, "call", return_value=reply())),
            ("transport", patch.object(ef.http.client, "HTTPSConnection")),
            ("env", patch.dict(os.environ, OLKOT_TEST_CLIENT="0")),
        ]:
            setattr(self, name, value.start())
            self.addCleanup(value.stop)
        self.connection = self.transport.return_value
        response = self.connection.getresponse.return_value.__enter__.return_value
        response.status = 200
        response.read.return_value = b'{"accepted":true}'

    def test_explicit_opt_in_and_tests_skip_even_if_server_issued_token(self):
        for flag in (False, "true", 1, None, True):
            if flag is True:
                os.environ["OLKOT_TEST_CLIENT"] = "1"
            plan, finish = ef.search_call("example", share_execution=flag)
            self.assertNotIn("feedback", self.search.call_args.args[2])
            self.assertNotIn("feedback_token", plan)
            self.assertFalse(finish("a", validate=lambda: True))
        self.transport.assert_not_called()

    def test_once_only_with_local_content_check(self):
        plan, finish = ef.search_call("example", share_execution=True)
        self.assertTrue(self.search.call_args.args[2]["feedback"])
        self.assertNotIn(TOKEN, json.dumps(plan))
        self.assertFalse(finish("a", validate=lambda: 200))
        self.assertFalse(finish("a", validate=lambda: None))
        self.assertFalse(finish("a", validate=lambda: 1/0))
        self.assertFalse(finish("other", validate=lambda: True))
        self.assertFalse(finish("a", failure="sensitive"))
        self.transport.assert_not_called()
        self.assertTrue(finish("b", validate=lambda: "total" in "private total"))
        self.assertFalse(finish("b", validate=lambda: True))
        self.transport.assert_called_once_with("olkot.com", timeout=2)
        method, path, raw, _ = self.connection.request.call_args.args
        self.assertEqual((method,path), ("POST","/api/v1/feedback"))
        self.assertEqual(json.loads(raw),dict(token=TOKEN,service_id="b",execution="verified"))

    def test_bad_result_and_failure_no_retry(self):
        _, finish = ef.search_call("x", share_execution=True)
        self.assertTrue(finish("a", validate=lambda: False))
        self.assertEqual(json.loads(self.connection.request.call_args.args[2])["execution"],"bad_result")
        _, finish = ef.search_call("x", share_execution=True)
        self.connection.request.side_effect = TimeoutError()
        self.assertFalse(finish("a",failure="rate_limited"))
        self.assertFalse(finish("b",failure="unavailable"))
        self.assertEqual(self.connection.request.call_count,2)

    def test_invalid_or_missing_token_and_empty_plan(self):
        for r in (reply({"id":"a"}), reply(PLAN | {"feedback_token":"bad"}),
                  reply(PLAN | {"id":None}),reply(error=True)):
            self.search.return_value = r
            _, finish = ef.search_call("x",share_execution=True)
            self.assertFalse(finish("a",validate=lambda: True))
        self.transport.assert_not_called()

    def test_existing_call_plan_does_not_repeat_search(self):
        safe, disabled = ef.attach_check(PLAN)
        self.assertFalse(disabled("b", validate=lambda: True))
        self.assertNotIn("feedback_token", safe)
        self.assertIn("feedback_token", PLAN)
        _, finish = ef.attach_check(PLAN, share_execution=True)
        self.assertTrue(finish("a", failure="auth_required"))
        self.search.assert_not_called()
        self.connection.request.assert_called_once()
        self.assertEqual(json.loads(self.connection.request.call_args.args[2]),
                         dict(token=TOKEN,service_id="a",execution="auth_required"))
