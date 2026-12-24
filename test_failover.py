import unittest
from datetime import datetime, timezone
import execution_feedback as ef


def route(name):
    return dict(id=name, endpoint="https://"+name+".example/mcp", tool="read_"+name,
                checked_at=datetime.now(timezone.utc).isoformat(), arguments={name: 7})


class Failover(unittest.TestCase):
    def setUp(self):
        self.plan = dict(route("first"), action="lookup", fallback=route("second"))
        self.seen = []

    def run_plan(self, first, *, allow=True):
        def invoke(entry):
            self.seen.append((entry["id"],entry["arguments"]))
            if entry["id"]=="first":
                if isinstance(first,Exception):
                    raise first
                return first
            return 7
        return ef.run_read(self.plan, invoke, approve=lambda action,entry: action=="lookup" and (entry["id"]=="first" or allow),
                           validate=lambda entry,result: result==7)

    def test_incomplete_repository_document_switches_without_url_argument(self):
        self.plan.update(action="get_repository_readme", arguments={"owner":"org","repo":"lib"})
        for preview in (
            {"content":[{"text":'{"readme":"Introduction","truncated":true}'}]},
            {"structuredContent":{"readme":"Introduction","truncated":True}},
        ):
            def invoke(entry):
                return preview if entry["id"] == "first" else {"readme":"Full text"}
            service, _ = ef.run_read(self.plan, invoke, approve=lambda *a: True, validate=lambda *a: True)
            self.assertEqual(service, "second")
        self.plan["action"] = "lookup"
        self.assertEqual(ef.run_read(self.plan, invoke, approve=lambda *a: True,
                                    validate=lambda *a: True)[0], "first")

    def test_verified_primary_stops(self):
        self.assertEqual(self.run_plan(7),("first",7))
        self.assertEqual(len(self.seen),1)

    def test_timeout_bad_output_and_limit_switch_once(self):
        for failure in (TimeoutError(),0,ef.ReadFailure("rate_limited"),{"isError":True}):
            self.seen.clear()
            self.assertEqual(self.run_plan(failure),("second",7))
            self.assertEqual(self.seen,[("first",{"first":7}),("second",{"second":7})])

    def test_fail_closed(self):
        for failure in (ef.ReadFailure("auth_required"),ef.ReadFailure("bad_arguments"),ValueError()):
            self.seen.clear()
            with self.assertRaises(type(failure)):
                self.run_plan(failure)
            self.assertEqual(len(self.seen),1)
        with self.assertRaises(ef.ReadFailure):
            self.run_plan(0,allow=False)
        self.assertFalse(any(k=="second" for k,_ in self.seen))

    def test_no_implicit_retry_or_expired_backup(self):
        for alt in (None,route("first"),dict(route("second"),checked_at="2020-02-02T12:00:00Z")):
            self.seen.clear()
            self.plan["fallback"]=alt
            with self.assertRaises(ef.ReadFailure):
                self.run_plan(TimeoutError())
            self.assertEqual(len(self.seen),1)

    def test_wrapped_web_responses_cannot_hide_failure(self):
        import json
        self.plan["action"]="extract_page"
        def attempt(error):
            self.seen.clear()
            def invoke(entry):
                self.seen.append(entry["id"])
                return {"content":[{"type":"text","text":json.dumps(error)}]} if entry["id"]=="first" else "ok"
            return ef.run_read(self.plan, invoke, approve=lambda a,e: True, validate=lambda e,r: True)
        for change in (dict(status=526),dict(status_code=503),dict(status=429),dict(truncated=True),dict(status=200,markdown=" ")):
            self.assertEqual(attempt(dict({"markdown":"placeholder"},**change)), ("second","ok"))
        for code in (401,402,403):
            with self.assertRaisesRegex(ef.ReadFailure,"auth_required"):
                attempt(dict(status=code,markdown="sign in"))
            self.assertEqual(self.seen, ["first"])
        self.assertEqual(attempt(dict(status=200,markdown="Useful text"))[0],"first")
