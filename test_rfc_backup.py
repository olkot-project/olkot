import unittest
from response_check import rfc_text, native_text, response_failure
from execution_feedback import ReadFailure,run_read
from test_failover import route

class Document(unittest.TestCase):
    def test_literal(self):
        url="https://www.ietf.org/rfc/rfc1234.txt"
        entry=dict(tool="page_to_markdown",arguments=dict(url=url))
        body="Request for Comments: 1234\nA * B\n[Page 2]"
        suffix="\n\n> This address already answers in clean text: nothing had to be converted.\n"
        def read(t):
            return rfc_text(entry,dict(content=[dict(type="text",text=t)]))
        self.assertTrue(native_text(entry,read(body+suffix)))
        for bad in (body,body+suffix+"extra",body.replace("1234","1235")+suffix,body[:-5]+suffix):
            self.assertIsNone(read(bad))

    def test_missing(self):
        p=dict(route("gitpicker"),action="get_repository_metadata",checks=["license"],fallback=route("other"))
        calls=[]
        def invoke(e):
            calls.append(e["id"])
            return dict(content=[dict(type="text",text="仓库不存在")])
        with self.assertRaises(ReadFailure) as err:
            run_read(p,invoke,approve=lambda *a:True,validate=lambda *a:True)
        self.assertEqual(err.exception.reason,"source_not_found")
        self.assertEqual(calls,["gitpicker"])

    def test_quota(self):
        text="""Unexpected token 'T', "Too Many R..." is not valid JSON"""
        obj=dict(content=[dict(type="text",text=text)])
        self.assertIsNone(response_failure(obj))
        self.assertEqual(response_failure(dict(obj,isError=True)),"rate_limited")
