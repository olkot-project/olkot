from test_failover import route
import execution_feedback as ef
import unittest


class Cooldown(unittest.TestCase):
    def setUp(self):
        self.now = 0
        self.session = ef.ReadSession(clock=lambda: self.now)
        self.p = dict(route("first"), action="lookup", fallback=route("backup"))
        self.calls = []
        self.authorized = []
        self.reason = "auth_required"

    def invoke(self, e):
        self.calls.append(e["id"])
        if e["id"] == "first":
            raise ef.ReadFailure(self.reason)
        return "ok"

    def call(self, public=None):
        return self.session.run_read(
            self.p,
            self.invoke,
            approve=lambda a, x: self.authorized.append(x["id"]) is None,
            validate=lambda *a: True,
            public_alternative=public,
        )

    def test_approval_and_expiration(self):
        for step in [0, 200, 295, 301]:
            self.now = step
            self.assertEqual(self.call(lambda *a: True), ("backup", "ok"))
        self.assertEqual(
            self.calls, ["first", "backup", "backup", "backup", "first", "backup"]
        )
        self.assertEqual(len(self.authorized), 8)
        with self.assertRaisesRegex(ef.ReadFailure, "auth_required"):
            self.call()
        self.assertEqual(len(self.calls), 6)
        self.assertNotIn("arguments", str(self.session._blocked))

    def test_no_cross_session_and_no_retry_after_bad_arguments(self):
        self.reason = "rate_limited"
        self.call()
        self.call()
        self.assertEqual(self.calls, ["first", "backup", "backup"])
        self.session = ef.ReadSession()
        self.reason = "bad_arguments"
        with self.assertRaisesRegex(ef.ReadFailure, "bad_arguments"):
            self.call()
        self.assertEqual(self.calls[-1], "first")
        self.assertFalse(self.session._blocked)
