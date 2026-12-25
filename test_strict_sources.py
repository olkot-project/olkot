import unittest
import json
from response_check import commune_point, _page_check
from execution_feedback import run_read,ReadFailure
from test_failover import route

def env(**obj):
    return {"content":[{"type":"text","text":json.dumps(obj)}]}

class StrictSources(unittest.TestCase):
    def test_points(self):
        plan=dict(arguments={"url":"https://geocoding-api.open-meteo.com/v1/search?name=Lyon&countryCode=FR&count=1"})
        url="https://geo.api.gouv.fr/communes?nom=Lyon&fields=nom,centre,code&limit=5"
        entry=dict(id="eat-sleep-code-toolbox",tool="fetch_as_markdown",arguments=dict(url=url))
        row=dict(nom="Lyon",centre=dict(type="Point",coordinates=[4.8,45.7]),code="69123")
        def invoke(rows,source=url):
            return commune_point(plan,entry,env(url=source,status=200,markdown=json.dumps(rows)))
        point=json.loads(invoke([row])["content"][0]["text"])
        self.assertEqual((point["latitude"],point["longitude"]),(45.7,4.8))
        self.assertIsNone(invoke([row],"https://example.org"))
        for rows in ([],[row,row],[dict(row,nom="Lyonne")],[dict(row,centre=dict(type="Point",coordinates=[20,127]))]):
            self.assertIsNone(invoke(rows))

    def test_plain(self):
        def check(s):return _page_check("plain_body",dict(content=[dict(type="text",text=s)]),"https://example.org/")
        self.assertTrue(check("def swap(**kwargs)"))
        self.assertFalse(check("this **is marked up**"))

    def test_release_absent(self):
        url="https://api.github.com/repos/public/repo/releases/latest"
        plan=dict(route("endtext"),action="get_github_release",tool="fetch_text",arguments={"url":url},fallback=route("other"))
        calls=[]
        def invoke(e):
            calls.append(e['id'])
            obj=dict(ok=False,url=url,final_url=url,status=404,error="http_status")
            return dict(env(**obj),structuredContent=obj,isError=True)
        with self.assertRaises(ReadFailure) as ex:
            run_read(plan,invoke,approve=lambda *a:True,validate=lambda *a:True)
        self.assertEqual(ex.exception.reason,"source_not_found")
        self.assertEqual(calls,["endtext"])
