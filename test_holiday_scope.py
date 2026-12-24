import json
import unittest
from test_failover import route
import execution_feedback as ef


class HolidayScope(unittest.TestCase):
    def check(self,first,second):
        p=dict(route("primary"),action="list_holidays",fallback=route("backup"),
               result_filter={"kind":"national_holidays"})
        def invoke(e):
            return {"content":[{"type":"text","text":json.dumps(first if e["id"]=="primary" else second)}]}
        name,reply=ef.run_read(p,invoke,approve=lambda *_:True,validate=lambda *_:True)
        return name,json.loads(reply["content"][0]["text"])

    def test_mixed_calendar(self):
        row={"date":"2030-03-01","nationwide":True}
        body={"holidays":[row,{"date":"2030-03-04","nationwide":False}],"count":2}
        self.assertEqual(self.check(body,{}),("primary",{"holidays":[row],"count":1}))

    def test_unknown_scope_fails_closed(self):
        incomplete={"holidays":[{"date":"2030-05-02","name":"Public day"}]}
        self.assertEqual(self.check(incomplete,[{"date":"2030-05-01","global":True}])[0],"backup")
        with self.assertRaises(ef.ReadFailure):
            self.check(incomplete,{"holidays":[{"nationwide":"true","date":"2030-05-01"}]})
