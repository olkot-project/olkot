import unittest
import json
from response_check import meets_requirements, response_failure,pdf_page_count
from execution_feedback import run_read
from test_failover import route

def env(data):
    return dict(content=[dict(type="text",text=json.dumps(data))])

class Structure(unittest.TestCase):
    def test_pages(self):
        self.assertIsNone(pdf_page_count(env(dict(pageSizes=["1: 612×792"]))))
        for bad in (True,0,-1,"unknown",None):
            self.assertIsNone(pdf_page_count(env(dict(pages=bad))))
        self.assertIsNone(pdf_page_count(env(dict(pages=3,pageCount=4))))
        self.assertEqual(pdf_page_count(env(dict(pages=8,pageSizes=["1: 612×792"]))),8)
        self.assertTrue(meets_requirements(dict(checks=["pdf_pages"]),{},env(dict(page_count=8))))

    def test_partial(self):
        data=dict(totalPages=3,pagesRead=[1,2,3],text="sample")
        self.assertIsNone(response_failure(env(data),require_complete=True))
        for pages in ([1,2],[1,3,3],[],[True,2,3]):
            self.assertEqual(response_failure(env(dict(data,pagesRead=pages)),require_complete=True),"bad_result")

    def test_robots(self):
        def ok(txt):
            return meets_requirements(dict(action="read_robots_txt"),{},env(dict(content_type="text/plain; charset=UTF-8",text=txt,markdown="User-agent: * Disallow: /")))
        self.assertTrue(ok("\ufeffUser-agent: *\nDisallow: /news # sitemap: later"))
        self.assertFalse(ok("# User-agent: *\nDisallow: /"))
        self.assertFalse(ok("User-agent: *\nDisallow: /a Allow: /b"))

    def test_mirror(self):
        url="https://www.ietf.org/rfc/rfc2324.txt"
        p=dict(route("first"),action="extract_page",checks=["plain_body"],
               fallback=dict(route("readm3"),arguments=dict(url=url),dependency="shared_source"))
        def invoke(e):
            if e["id"]=="first":raise TimeoutError()
            return dict(content=[dict(type="text",text="# RFC\n\nSource: "+url+" (text, 15 characters)\n\nA short sample.")])
        service,value=run_read(p,invoke,approve=lambda *a:True,validate=lambda *a:True)
        self.assertEqual(service,"readm3")
        self.assertEqual(value["content"][0]["text"],"A short sample.")
