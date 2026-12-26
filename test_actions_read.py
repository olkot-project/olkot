import json
import unittest
from datetime import datetime, timezone
from unittest.mock import Mock

from execution_feedback import run_read, ReadFailure

REPO = "example/widget"
URL = f"https://api.github.com/repos/{REPO}/actions/runs?per_page=2"
ROWS = [{"id": i, "status": "completed", "conclusion": "success",
         "html_url": f"https://github.com/{REPO}/actions/runs/{i}"} for i in (21, 20)]
BODY = {"total_count": 27, "workflow_runs": ROWS}


def plan():
    stamp = datetime.now(timezone.utc).isoformat()
    alternate = dict(id="citrel-reader", endpoint="https://reader.citrel.ai/mcp",
                     tool="read_page", arguments={"url": URL}, checked_at=stamp,
                     dependency="shared_source")
    return dict(id="endtext", endpoint="https://endtext.io/mcp", tool="fetch_text",
                arguments={"url": URL}, action="list_builds", checks=["builds"],
                checked_at=stamp, fallback=alternate)


def citrel(body=BODY, source=URL):
    return {"content": [{"type": "text", "text": f"Source: {source}\nMode: plain. No key in use: test\n\n" + json.dumps(body)}]}


class ActionsRead(unittest.TestCase):
    def read(self, value):
        return run_read(plan(), Mock(side_effect=[TimeoutError(), value]),
                        approve=lambda *_: True, validate=lambda *_: True)

    def test_bound_plain_mode(self):
        provider, value = self.read(citrel())
        self.assertEqual(provider, "citrel-reader")
        self.assertEqual(json.loads(value["content"][0]["text"]), BODY)

    def test_reject_partial_foreign_and_ambiguous_evidence(self):
        wrong = dict(ROWS[0], html_url="https://github.com/other/widget/actions/runs/21")
        prefix = citrel()["content"][0]["text"]
        for value in (citrel(source=URL+"x"), citrel(dict(BODY, truncated=True)),
                      citrel(dict(BODY, workflow_runs=[wrong, ROWS[1]])),
                      citrel(dict(BODY, workflow_runs=ROWS[:1])),
                      citrel(dict(BODY, workflow_runs=[ROWS[0]]*2)),
                      citrel(dict(BODY, status=403)), dict(citrel(), isError=True),
                      dict(citrel(), structuredContent=BODY),
                      {"content": citrel()["content"]*2},
                      *[{"content": [{"type": "text", "text": text}]} for text in
                        (prefix[:-1], prefix+" \ntrailing text", "Extra\n"+prefix)]):
            with self.subTest(value=value), self.assertRaises(ReadFailure):
                self.read(value)


def endtext(**overrides):
    data = dict(status=200, url=URL, final_url=URL, ok=True, truncated=False, text=json.dumps(BODY))
    return {"structuredContent": dict(data, **overrides)}


def search(route):
    return {"content": [{"type": "text", "text": json.dumps(route)}]}


class HostRead(unittest.TestCase):
    def read(self, *results, route=None, **options):
        from unittest.mock import patch
        from integrations.github_runs import public_runs
        with patch("integrations.github_runs._remote", side_effect=[search(route or plan()), *results]) as remote:
            report = public_runs(REPO, **options)
        self.calls = [c.args for c in remote.call_args_list]
        return report

    def test_only_run_fields(self):
        result = self.read(endtext())
        self.assertEqual(result["runs"], [{k: row[k] for k in ("id", "status", "conclusion")} for row in ROWS])
        self.assertFalse(result["used_backup"])
        self.assertTrue(all(c[-1] for c in self.calls))
        self.assertNotIn("feedback", self.calls[0][2])

    def test_skip_failed_reader(self):
        result = self.read(citrel(), unavailable="endtext")
        self.assertTrue(result["used_backup"])
        self.assertEqual([c[1] for c in self.calls], ["search_resources", "read_page"])

    def test_failover(self):
        for failure in (ReadFailure("unavailable"), endtext(truncated=True),
                        endtext(text=json.dumps(dict(BODY, workflow_runs=[dict(ROWS[0], conclusion="unsafe text"), ROWS[1]])))):
            self.assertTrue(self.read(failure, citrel())["used_backup"])
            self.assertEqual(len(self.calls), 3)

    def test_stop_on_redirect_or_denial(self):
        for reply in (endtext(final_url=URL+"x"), endtext(status=301), endtext(status=403),
                      endtext(status=429), endtext(status=502), {"isError": True}):
            self.assertFalse(self.read(reply)["runs"])
            self.assertEqual(len(self.calls), 2)

    def test_unapproved_routes_never_run(self):
        for change in (dict(id="unknown"), dict(endpoint="https://endtext.io/mcp?go"),
                       dict(arguments={"url": URL, "extra": 1}), dict(tool="post"),
                       dict(action="modify"), dict(checked_at="2000-01-01T00:00:00Z")):
            self.assertFalse(self.read(route=dict(plan(), **change))["runs"])
            self.assertEqual(len(self.calls), 1)
            alternate = dict(plan()["fallback"], **change)
            self.assertFalse(self.read(ReadFailure("unavailable"), route=dict(plan(), fallback=alternate))["runs"])
            self.assertEqual(len(self.calls), 2)

    def test_host_bound_repo(self):
        import inspect
        from integrations.github_runs import bind
        self.assertFalse(inspect.signature(bind(REPO)).parameters)
        for repo in ("owner/..", "a/b?token=x", "evil.com/x", "a/b/c", "a/ghp_123456789", "a/b\n"):
            with self.assertRaises(ValueError):
                bind(repo)

    def test_feedback_only_after_explicit_live_success(self):
        from unittest.mock import patch
        route = dict(plan(), feedback_token="f"*24)
        with patch("execution_feedback._post", return_value=True) as send:
            with patch.dict("os.environ", OLKOT_TEST_CLIENT="1"):
                self.read(endtext(), test=False, route=route, share_execution=True)
                send.assert_not_called()
                self.assertNotIn("feedback", self.calls[0][2])
            with patch.dict("os.environ", OLKOT_TEST_CLIENT="0"):
                self.read(endtext(status=403), test=False, route=route, share_execution=True)
                self.read(endtext(), test=False, route=route)
                send.assert_not_called()
                report = self.read(citrel(), test=False, route=route, share_execution=True, unavailable="endtext")
                self.assertTrue(report["feedback_accepted"])
                send.assert_called_once_with(dict(token="f"*24, service_id="citrel-reader", execution="verified"))

    def test_structured_reader_contract(self):
        provider, value = run_read(plan(), lambda _: endtext(), approve=lambda *_: True,
                                   validate=lambda _, v: v["structuredContent"]["url"] == URL)
        self.assertEqual(provider, "endtext")
        self.assertEqual(value, endtext())
