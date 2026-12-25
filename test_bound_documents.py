import base64
import json
import unittest
from execution_feedback import run_read, ReadFailure
from test_failover import route

def call(action,check,url,payload):
    plan=dict(route("reader"),action=action,checks=[check],arguments=dict(url=url))
    result={"content":[{"type":"text","text":json.dumps(payload)}]}
    _, value=run_read(plan,lambda _:result,approve=lambda *a:True,validate=lambda *a:True)
    return value["content"][0]["text"]

class BoundDocuments(unittest.TestCase):
    def test_release_is_not_component(self):
        url="https://api.github.com/repos/example/widgets/releases/latest"
        doc=dict(tag_name="build-2026-04-17",html_url="https://github.com/example/widgets/releases/tag/build-2026-04-17",
                 body="Dependency release v3.4.5",draft=False,prerelease=False)
        def read(obj):
            return call("get_github_release","release",url,dict(status=200,url_final=url,body=json.dumps(obj)))
        self.assertEqual(json.loads(read(doc))["tag_name"],"build-2026-04-17")
        for bad in [dict(doc,tag_name=None),dict(doc,prerelease=True),dict(doc,draft=True),
                    dict(doc,html_url=doc["html_url"].replace("widgets","other")),dict(body=doc["body"])]:
            with self.assertRaises(ReadFailure):
                read(bad)

    def test_readme_must_be_the_whole_file(self):
        url="https://api.github.com/repos/example/widgets/readme"
        text="# Très utile\n\nRead the quick start section to use widgets.\n"
        data=text.encode()
        doc=dict(path="readme.md",encoding="base64",type="file",size=len(data),
                 content=base64.encodebytes(data).decode(),url=url[:-6]+"contents/readme.md?ref=main")
        def read(obj):
            return call("get_repository_readme","readme",url,dict(ok=True,status=200,final_url=url,text=json.dumps(obj)))
        self.assertEqual(read(doc),text)
        for bad in [dict(doc,size=10),dict(doc,content="!"),dict(doc,path="other.md"),
                    dict(doc,url=doc["url"].replace("widgets","foo")),dict(doc,encoding="none")]:
            with self.assertRaises(ReadFailure):read(bad)

    def test_literal_syntax_in_text(self):
        url="https://example.org/manual.txt"
        text="Use ** for exponentiation.\n# Keep this heading.\nA ** B"
        data=dict(status=200,ok=True,truncated=False,content_type="text/plain; charset=utf-8",
                  final_url=url,chars=len(text),text=text)
        def read(obj):return call("extract_page","plain_body",url,obj)
        self.assertEqual(read(data),text)
        for bad in [dict(data,chars=122),dict(data,truncated=True),dict(data,final_url="https://example.org/login"),
                    dict(data,text="<html><body>Access denied</body></html>",chars=39)]:
            with self.assertRaises(ReadFailure):read(bad)


    def test_provider_release_header(self):
        from response_check import github_document
        url="https://api.github.com/repos/example/widgets/releases/latest"
        doc=json.dumps(dict(tag_name="v1.0",html_url="https://github.com/example/widgets/releases/tag/v1.0",
                            draft=False, prerelease=False))
        entry=dict(id="citrel-reader",tool="read_page",arguments=dict(url=url))
        def read(t,e=entry):
            return github_document("get_github_release",e,dict(content=[dict(type="text",text=t)]))
        valid=f"Source: {url}\nMode: plain. No key in use: 5 free reads left today on this network.\n\n{doc}"
        self.assertEqual(json.loads(read(valid)["content"][0]["text"])["tag_name"],"v1.0")
        for bad in [valid.replace("widgets","other",1),valid+" read more",valid+"\n"+doc,
                    valid.replace("Mode: plain.","Mode: partial."),valid[:-2]]:
            self.assertIsNone(read(bad))
        self.assertIsNone(read(valid,dict(entry,id="other")))

class ReadmeFallback(unittest.TestCase):
    def test_cited_readme_after_missing_markdown(self):
        url="https://api.github.com/repos/example/lib/readme"
        text="Project documentation\n=====================\n\nBuild with make.\n"
        data=text.encode()
        doc=json.dumps(dict(path="README.rst",type="file",size=len(data),encoding="base64",
                            url=url[:-6]+"contents/README.rst",content=base64.b64encode(data).decode()))
        header=f"# readme\n\nSource: {url} (text, {len(doc):,} characters)\n\n"
        backup=dict(route("readm3"),tool="read_url",arguments=dict(url=url),dependency="shared_source")
        raw="https://raw.githubusercontent.com/example/lib/HEAD/README.md"
        plan=dict(route("botthru"),tool="read_url",arguments=dict(url=raw),action="get_repository_readme",
                  checks=["readme"],fallback=backup)
        def read(body):
            def invoke(entry):
                value=json.dumps(dict(status=404,ok=False,final_url=raw)) if entry["id"]=="botthru" else body
                return dict(content=[dict(type="text",text=value)])
            _,res=run_read(plan,invoke,approve=lambda *a:True,validate=lambda *a:True)
            return res["content"][0]["text"]
        self.assertEqual(read(header+doc),text)
        for bad in (header.replace("/lib/","/other/")+doc, header+doc[:-1], header+doc+" trailing",
                    header.replace(str(len(doc)),"0")+doc,header+doc.replace("README.rst","passwd.txt")):
            with self.assertRaises(ReadFailure):
                read(bad)
