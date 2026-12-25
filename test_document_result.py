import json
import unittest
from response_check import document_status,meets_requirements


class DocumentResult(unittest.TestCase):
    def test_chain(self):
        url="https://example.org/"
        entry=dict(id="instant-indexnow",tool="check_redirects",arguments=dict(url=url))
        plan=dict(action="read_redirect_chain")
        data=dict(startUrl=url,finalUrl=url,hops=[dict(url=url,status=403)])
        def value():
            return dict(content=[dict(type="text",text=json.dumps(data))])
        self.assertEqual(document_status(entry,value()),"source_forbidden")
        self.assertFalse(meets_requirements(plan,entry,value()))
        data["hops"][0]["status"]=200
        self.assertTrue(meets_requirements(plan,entry,value()))
        data["finalUrl"]+="other"
        self.assertFalse(meets_requirements(plan,entry,value()))

    def test_navigation(self):
        menu="# Documentation\n" + "- [Reference](guide)\n"*100
        def check(text):
            return meets_requirements(dict(action="extract_page",checks=["markdown_body"]),
                                      dict(arguments=dict(url="https://example.org/")),
                                      dict(content=[dict(text=text)]))
        self.assertFalse(check(menu))
        self.assertTrue(check(menu+"\nThe text of the document must be present."))

    def test_upstream(self):
        self.assertEqual(document_status(dict(id="sidetrip",tool="get_readme",arguments=dict(owner="demo",repo="empty")),
                                         dict(content=[dict(text="demo/empty has no README.")])), "readme_unavailable")
        self.assertEqual(document_status(dict(tool="pdf_to_text",arguments=dict(url="https://example.org/a.pdf")),
                                         dict(content=[dict(text="The file URL returned HTTP 403.")])), "source_forbidden")


    def test_state(self):
        plan=dict(checks=["us_location"],location=dict(city="Portland",state="Maine"))
        def check(region):
            obj=dict(results=[dict(name="Portland",country_code="US",admin1=region,latitude=43.66,longitude=-70.26)])
            return meets_requirements(plan,{},dict(content=[dict(text=json.dumps(obj))]))
        self.assertFalse(check("Oregon"))
        self.assertTrue(check("Maine"))

    def test_pdf_nested(self):
        entry=dict(tool="pdf_to_text",arguments=dict(file=dict(url="https://example.org/test.pdf")))
        self.assertEqual(document_status(entry,dict(content=[dict(text="The file URL returned HTTP 404.")])), "source_not_found")
