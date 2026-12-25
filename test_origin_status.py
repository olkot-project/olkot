from test_failover import route
from execution_feedback import ReadSession,ReadFailure
from response_check import document_status,meets_requirements
import unittest
import json


class DocumentEvidence(unittest.TestCase):
    def test_status_scoped_to_exact_resource(self):
        url='https://example.org/map.xml'
        entry=dict(arguments=dict(url=url),tool='check_sitemap')
        def code(v):
            return document_status(entry,{"content":[dict(text=json.dumps(v))]})
        self.assertEqual(code(dict(files=[dict(url=url,status=404)])),"source_not_found")
        self.assertIsNone(code(dict(files=[dict(url=url+"/nested",status=404)])))
        self.assertIsNone(code(dict(status=403,url=url,meta={},error="API denied")))
        self.assertIsNone(code(dict(status=200,url=url,markdown="HTTP 403")))
        self.assertEqual(code(dict(status=403,url=url,meta={})),"source_forbidden")

    def test_no_second_reader_for_blocked_source(self):
        url='https://example.org/doc'
        p=dict(route('one'),action='extract_page',arguments=dict(url=url),fallback=route('two'))
        attempts=[]
        def invoke(entry):
            attempts.append(entry['id'])
            return dict(structuredContent=dict(status=403,ok=False,final_url=url))
        with self.assertRaisesRegex(ReadFailure,"source_forbidden"):
            ReadSession().run_read(p,invoke,approve=lambda *a:True,validate=lambda *a:True,public_alternative=lambda *a:True)
        self.assertEqual(len(attempts),1)

    def test_robots_does_not_need_a_ban(self):
        def ok(t):
            return meets_requirements(dict(action="read_robots_txt"),{},dict(content=[dict(text=t)]))
        self.assertTrue(ok("User-agent: *\n"))
        self.assertFalse(ok("Link to /robots.txt"))

    def test_converted_issue(self):
        url="https://github.com/Example/App/issues/32"
        self.assertEqual(document_status(dict(arguments=dict(url=url)),
            dict(structuredContent=dict(final_url=url.replace("issues","discussions")))),"issue_converted")
