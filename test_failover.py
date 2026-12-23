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
