from test_failover import route
import execution_feedback as ef
import unittest


class Dependency(unittest.TestCase):
    def setUp(self):
        self.p=dict(route("a"),action="parse_csv",fallback=route("b"))
        self.seen=[]

    def read(self, error, relation, allow=True, session=None):
        self.p["fallback"]["dependency"]=relation
        def invoke(entry):
            self.seen.append(entry['id'])
            if entry['id']=="b":
                return "verified"
            if isinstance(error,Exception):
                raise error
            return error
        return ef.run_read(self.p,invoke,approve=lambda a,e: allow or e["id"]=="a",
            validate=lambda e,v: v=="verified",session=session)

    def test_source_failure(self):
        for how in (ef.ReadFailure("source_unavailable"),{"structuredContent":{"upstream_status":503}}):
            for value in ("shared_source",None,"unknown","spoof"):
                self.seen.clear()
                with self.assertRaisesRegex(ef.ReadFailure,"source_unavailable"):
                    self.read(how,value)
                self.assertEqual(self.seen,["a"])
            self.assertEqual(self.read(how,"independent"),("b","verified"))
            with self.assertRaises(ef.ReadFailure):
                self.read(how,"independent",False)

    def test_timeout_and_recovery(self):
        clock=[0]
        session=ef.ReadSession(clock=lambda: clock[0])
        for t in [0,10,31]:
            clock[0]=t
            self.assertEqual(self.read(TimeoutError(),"shared_source",session=session),("b","verified"))
        self.assertEqual(self.seen,["a","b","b","a","b"])

    def test_no_same_origin(self):
        self.p["fallback"]["endpoint"]=self.p["endpoint"]+"/another"
        with self.assertRaises(ef.ReadFailure):
            self.read(TimeoutError(),"independent")
        self.assertEqual(self.seen,["a"])
