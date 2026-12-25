import json
import unittest
from response_check import plain_body, meets_requirements


def page(body):
    return {"content":[dict(type="text",text=json.dumps(dict(text=body)))]}


class PageEvidence(unittest.TestCase):
    def check(self,rule,body,url="https://example.org/"):
        return meets_requirements(dict(action="extract_page",checks=[rule]),dict(arguments=dict(url=url)),page(body))

    def test_format_is_in_body(self):
        text="# Documentation\nRead [manual](https://example.org/) for **usage**."
        self.assertTrue(self.check("markdown_body",text))
        self.assertFalse(self.check("plain_body",text))
        result=plain_body(page(text))
        self.assertEqual(result["content"][0]["text"],"Documentation\nRead manual for usage.")
        self.assertFalse(self.check("markdown_body","A title and some body text."))

    def test_numeric_footnotes(self):
        source="Unit price [[ 12 ]](https://example.org/docs#f1) and quantity [[3]](#second)."
        out=plain_body(page(source))["content"][0]["text"]
        self.assertEqual(out, "Unit price [12] and quantity [3].")
        self.assertTrue(self.check("plain_body",out))
        broken=plain_body(page("Article [[ 2 ]](https://example.org"))["content"][0]["text"]
        self.assertFalse(self.check("plain_body",broken))
        truncated={"content":[dict(type="text",text=json.dumps(dict(text=source,truncated=True)))]}
        self.assertEqual(plain_body(truncated)["content"][0]["text"],"")

    def test_not_just_navigation(self):
        url="https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.sort/"
        self.assertFalse(self.check("node_manual","- [Sort](/sort/)\n## Other nodes",url))
        self.assertTrue(self.check("node_manual","## Sort\n## Node parameters\n"+"Field name "*10,url))
        self.assertTrue(self.check("node_manual","# Sort node\nUse to sort rows.\n## Parameters\n"+"Choose a field. "*8,url))

    def test_each_article(self):
        url="https://export.arxiv.org/api/query?search_query=all:radio+AND+all:stars&max_results=1"
        xml='<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>https://arxiv.org/abs/2110.12345</id><title>Radio</title><summary>Young stars</summary></entry></feed>'
        self.assertTrue(self.check("paper_matches",xml,url))
        self.assertFalse(self.check("paper_matches",xml.replace("stars","galaxies"),url))
        self.assertFalse(self.check("paper_matches",xml,url[:-1]+"2"))
        self.assertFalse(self.check("paper_matches","<!DOCTYPE feed>"+xml,url))

    def test_issue_redirect(self):
        url="https://github.com/example/project/issues/83"
        entry={"arguments":{"url":url}}
        for final,ok in [(url,True),(url.replace("issues","discussions"),False)]:
            value={"content":[{"text":json.dumps({"final_url":final})}]}
            self.assertEqual(meets_requirements({"action":"get_repository_issue"},entry,value),ok)

    def test_source_challenge(self):
        from execution_feedback import _source_denied
        url="https://example.org/news/"
        entry={"tool":"check_meta_tags","arguments":{"url":url}}
        meta=dict(status=403, url=url, meta={"title":"Just a moment..."})
        self.assertTrue(_source_denied(entry,{"structuredContent":meta}))
        for change in [dict(url="https://example.net"),dict(status=429),dict(error="key"),dict(redirected=True)]:
            self.assertFalse(_source_denied(entry,{"structuredContent":dict(meta,**change)}))

    def test_atom_window(self):
        from response_check import filter_papers
        u="https://export.arxiv.org/api/query?search_query=all:galaxies&max_results="
        plan=dict(arguments=dict(url=u+"1"),result_filter=dict(kind="paper_matches",limit=1))
        e=dict(arguments=dict(url=u+"4"))
        doc="<feed><entry><id>https://arxiv.org/abs/2201.12345</id><title>Unrelated</title></entry><entry><id>https://arxiv.org/abs/2211.12344</id><title>A galaxy</title></entry></feed>"
        v=filter_papers(plan,e,page(doc))
        self.assertIn("A galaxy",v["content"][0]["text"])
        self.assertNotIn("Unrelated",str(v))
        self.assertIsNone(filter_papers(plan,dict(arguments=dict(url=u.replace("galaxies","galaxy")+"4")),page(doc)))
        self.assertIsNone(filter_papers(plan,e,page(doc.replace("galaxy","comet"))))
