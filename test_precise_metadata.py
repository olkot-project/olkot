import unittest,json
from test_failover import route
from response_check import pdf_page_count
from execution_feedback import run_read,ReadFailure

class Metadata(unittest.TestCase):
    def test_info(self):
        def info(n):
            return dict(structuredContent=dict(info=dict(page_count=n)),content=[dict(text='Info: {"page_count": 4}')])
        self.assertEqual(pdf_page_count(info(4)),4)
        for n in (False,0,"4",3,None,4.0):
            self.assertIsNone(pdf_page_count(info(n)))
        self.assertIsNone(pdf_page_count(dict(content=[dict(text="4 sampled pages")])))
        self.assertIsNone(pdf_page_count(dict(structuredContent=dict(info=dict(error=True,page_count=4)))))

    def test_country(self):
        url="https://api.worldbank.org/v2/country/EE?format=json"
        alt=dict(route("eat-sleep-code-toolbox"),tool="fetch_as_markdown",endpoint="https://toolbox.eat-sleep-code.com/mcp",arguments=dict(url=url))
        plan=dict(route("country-generator"),action="lookup_country",tool="get_country",arguments=dict(query="EE",locale="en"),fallback=alt)
        def read(code,allow=True):
            seen=[]
            def invoke(entry):
                if entry["id"]==plan["id"]:raise ReadFailure("unavailable")
                self.assertTrue(allow)
                self.assertEqual(seen,["lookup_country","extract_page"])
                data=json.dumps([dict(total=1),[dict(iso2Code=code,capitalCity="Tallinn")]])
                return dict(content=[dict(type="text",text=json.dumps(dict(url=url,status=200,markdown=data)))])
            return run_read(plan,invoke,approve=lambda a,e:seen.append(a) or len(seen)==1 or allow,validate=lambda e,v:"Tallinn" in str(v))
        self.assertEqual(read("EE")[0],alt["id"])
        with self.assertRaises(ReadFailure):read("EE",False)
        with self.assertRaises(ReadFailure):read("SE")
        alt["arguments"]["url"]=url+"&next=1"
        with self.assertRaises(ReadFailure):read("EE")
