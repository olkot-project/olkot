import unittest
from test_failover import route
import execution_feedback as ef


class CheckResult(unittest.TestCase):
    def attempt(self,checks,first,second,action="get_repository_metadata",allow=True):
        p=dict(route('first'),action=action,checks=checks,fallback=route('second'))
        calls=[]
        def invoke(item):
            calls.append(item["id"])
            return {"content":[{"type":"text","text":first if item["id"]=="first" else second}]}
        result=ef.run_read(p,invoke,approve=lambda a,e:allow or e["id"]=="first",validate=lambda *_:True)
        return result[0],calls

    def test_demanded_fields(self):
        for checks,a,b in [
            (["stars","branch"],'{"stargazers_count":7}','{"stargazers_count":7,"default_branch":"dev"}'),
            (["license"],'{"license":null}','{"license":{"spdx_id":"MIT"}}'),
            (["coordinates"],'{"latitude":0}','{"latitude":0,"longitude":23.5}'),
            (["csv_table"],"No tables were found","```csv\nx,y\n3,7\n```"),
            (["weather"],'{"forecast":"no data"}','{"current_condition":[{"temp_C":"-2"}]}'),
        ]:
            with self.subTest(checks=checks):
                self.assertEqual(self.attempt(checks,a,b),("second",["first","second"]))

    def test_reject_both_and_unapproved(self):
        for allow in (False,True):
            with self.assertRaises(ef.ReadFailure):
                self.attempt(["stars"],"not enough information","try a different page",allow=allow)

    def test_no_implicit_instructions(self):
        with self.assertRaises(ef.ReadFailure):
            self.attempt(["run user command"],'{"value":1}',"text")
        self.assertEqual(self.attempt(["stars"],'{"stargazers_count":0}',"text")[0],"first")


    def test_repository_summary(self):
        for summary in ('{"description":"A small public library"}', "## Org/Repo\n\nA public desktop utility.\n\n- Stars: 0"):
            with self.subTest(summary=summary):
                self.assertEqual(self.attempt(["description"],'{"description":null}',summary),
                                 ("second",["first","second"]))
        with self.assertRaises(ef.ReadFailure):
            self.attempt(["description"],'{"description":""}',"## org/repo\n\n- Stars: 1")

    def test_unusable_license(self):
        for text in ('{"license":{"name":"Other","spdx_id":"NOASSERTION"}}',
                     '{"license":null,"name":"example project"}'):
            with self.subTest(text=text):
                self.assertEqual(self.attempt(["license"],text,'{"license":"Apache-2.0"}')[0],"second")
