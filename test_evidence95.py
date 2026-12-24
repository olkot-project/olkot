import json
import unittest
from response_check import meets_requirements, response_failure, open_graph_title

class Evidence(unittest.TestCase):
    def accepts(self, rule, data):
        return meets_requirements({"checks":[rule]}, {"arguments":{"limit":2}},
                                  {"content":[{"text":json.dumps(data)}]})

    def test_summary(self):
        rows=[dict(link="https://example.org/"+i,title=i,summary="The summary for story "+i) for i in ("one","two")]
        self.assertTrue(self.accepts("feed_summaries",{"items":rows}))
        self.assertFalse(self.accepts("feed_summaries",{"items":[rows[0],rows[0]]}))
        rows[0]["summary"]="one"
        self.assertFalse(self.accepts("feed_summaries",{"items":rows}))

    def test_title(self):
        page=dict(status=200,meta=dict(title="Ordinary title",twitterTitle="Tweet"))
        self.assertFalse(self.accepts("og_title",page))
        page["meta"]["og"]={}
        self.assertEqual(open_graph_title(page),(True,None))
        self.assertTrue(self.accepts("og_title",page))
        page["meta"]["og"]={"og:title":"Preview"}
        self.assertEqual(open_graph_title(page),(True,"Preview"))
        page["status"]=404
        self.assertFalse(self.accepts("og_title",page))

    def test_forecast(self):
        rows=[dict(date="2026-07-0"+str(i),maxtempC="0",mintempC="-3") for i in (1,2,3)]
        self.assertTrue(self.accepts("forecast_3d",{"weather":rows}))
        for bad in [rows[:1],rows[::-1],[rows[0]]*3]:
            self.assertFalse(self.accepts("forecast_3d",{"weather":bad}))
        self.assertFalse(self.accepts("current_weather",{"weather":rows}))
        self.assertTrue(self.accepts("current_weather",{"current_condition":[{"temp_C":"-7"}]}))

    def test_limit(self):
        self.assertEqual(response_failure({"content":[{"text":'{"ok":false,"error":"rate_limited"}'}]},public_fetch=True),"rate_limited")
        self.assertIsNone(response_failure({"content":[{"text":'{"status":200,"text":"rate_limited"}'}]},public_fetch=True))

    def test_ocr(self):
        self.assertFalse(self.accepts("ocr_text",{"files":[1],"text":" "}))
        self.assertTrue(self.accepts("ocr_text",{"files":[1],"text":"Invoice total"}))
