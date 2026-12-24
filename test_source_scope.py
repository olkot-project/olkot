from test_failover import route
import execution_feedback as ef
import unittest


class SourceScope(unittest.TestCase):
    def test_origin_denial_does_not_block_an_unrelated_source(self):
        session=ef.ReadSession()
        attempted=[]
        def invoke(entry):
            u=entry["arguments"]["url"]
            attempted.append(u)
            if "first.example" in u:
                return {"structuredContent":{"url":u,"status":403,"rendered":False}}
            return {"ok":True}
        def read(u):
            p=dict(route("reader"),action="extract_page",arguments={"url":u})
            return session.run_read(p,invoke,approve=lambda *a:True,validate=lambda *a:True)
        for path in ("one","two"):
            with self.assertRaisesRegex(ef.ReadFailure,"auth_required"):
                read("https://first.example/"+path)
        self.assertEqual(read("https://second.example/") [0],"reader")
        self.assertEqual(len(attempted),2)
        self.assertNotIn("first.example",str(session._blocked))

    def test_provider_scope_is_preserved(self):
        for reason in ("auth_required","rate_limited"):
            session=ef.ReadSession()
            calls=[]
            def invoke(entry):
                calls.append(entry["id"])
                raise ef.ReadFailure(reason)
            for url in ("https://first.example/","https://other.example/"):
                p=dict(route("reader"),action="extract_page",arguments={"url":url})
                with self.assertRaisesRegex(ef.ReadFailure,reason):
                    session.run_read(p,invoke,approve=lambda *a:True,validate=lambda *a:True)
            self.assertEqual(calls,["reader"])
