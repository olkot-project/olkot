"""Only a local host policy may authorize a new public provider after a challenge."""
from test_failover import route
import execution_feedback as ef
import unittest

class Alternate(unittest.TestCase):
    def run_call(self, authorize, *, alt=None, allow=True, reason="auth_required"):
        self.seen=[]
        plan=dict(route("one"),action="read",fallback=alt or route("two"))
        def invoke(entry):
            self.seen.append(entry["id"])
            if len(self.seen)==1:raise ef.ReadFailure(reason)
            return "data"
        return ef.run_read(plan, invoke, approve=lambda a,s:s["id"]=="one" or allow,
                           validate=lambda s,v:v=="data", public_alternative=authorize)

    def test_two_approvals_required(self):
        self.assertEqual(self.run_call(lambda a,p,b:a=="read" and b==route_like("two") and p==route_like("one")),("two","data"))
        for policy in [None,False,True,lambda *args:1,lambda *args:False]:
            with self.assertRaisesRegex(ef.ReadFailure,"auth_required"):self.run_call(policy)
            self.assertEqual(self.seen,["one"])
        with self.assertRaises(ef.ReadFailure):self.run_call(lambda *a:True,allow=False)
        self.assertEqual(self.seen,["one"])

    def test_no_same_host_or_untrusted_url(self):
        for url in ["https://one.example/v2","https://ONE.EXAMPLE./mcp","https://joe@other.example/mcp","https://two.example:8042/mcp","https://[","http://other.example"]:
            with self.assertRaises(ef.ReadFailure):self.run_call(lambda *a:True,alt=dict(route("two"),endpoint=url))
            self.assertEqual(self.seen,["one"])

    def test_bad_arguments_never_retried(self):
        with self.assertRaisesRegex(ef.ReadFailure,"bad_arguments"):self.run_call(lambda *a:True,reason="bad_arguments")
        self.assertEqual(self.seen,["one"])

def route_like(name):
    return "https://"+name+".example/mcp"
