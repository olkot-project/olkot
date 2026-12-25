import unittest,json
from code_examples import read_examples
from execution_feedback import ReadFailure
from test_failover import route

class CodeExamples(unittest.TestCase):
    def setUp(self):
        self.plan=dict(route("grep-app"),endpoint="https://mcp.grep.app",tool="searchGitHub",
                       arguments=dict(query="useCallback("),action="search_code",fallback=None)
        self.row=dict(type="content",repository="github.com/example/tools",path="src/ui.ts",
                      lineMatches=[dict(line="const save = useCallback(fn, [])",lineNumber=11)])
        self.urls=[]

    def perform(self,reason="unavailable",policy=True,partial=False):
        def invoke(item):
            raise ReadFailure(reason)
        def fetch(url):
            self.urls.append(url)
            return "event: matches\ndata: "+json.dumps([self.row])+"\n\n"+("" if partial else "event: done\ndata: {}\n\n")
        return read_examples(self.plan,invoke,approve=lambda *a:True,validate=lambda *a:True,
                             approve_http=lambda *a:policy,fetch=fetch)

    def test_result_and_exact_match(self):
        who,value=self.perform()
        self.assertEqual(who,"sourcegraph")
        self.assertIn("src/ui.ts",value["content"][0]["text"])
        self.assertEqual(len(self.urls),1)
        self.assertTrue(self.urls[0].startswith("https://sourcegraph.com/.api/search/stream?"))
        with self.assertRaises(ReadFailure):
            self.perform(partial=True)
        self.row["lineMatches"][0]["line"]="import react"
        with self.assertRaises(ReadFailure):
            self.perform()

    def test_access_and_scope(self):
        for reason in ("auth_required","bad_arguments","rate_limited"):
            with self.assertRaises(ReadFailure):
                self.perform(reason)
        with self.assertRaises(ReadFailure):
            self.perform(policy=False)
        for symbol in ("name repo:org","my_token","https://example.com","x"*65):
            self.plan["arguments"]["query"]=symbol
            with self.assertRaises(ReadFailure):
                self.perform()
        self.assertFalse(self.urls)

    def test_skip_unapproved_primary(self):
        with self.assertRaises(ReadFailure):
            read_examples(self.plan,lambda e:self.fail("attempted"),approve=lambda *a:False,
                          validate=lambda *a:True,approve_http=lambda *a:self.fail("alternate"),
                          fetch=lambda url:self.fail("fetch"))

    def test_explicit_public_symbol(self):
        from code_examples import public_examples
        def explicit(s):
            return public_examples(s,approve_http=lambda s,u:s=="useCallback(",
                fetch=lambda u:self.urls.append(u) or "event: matches\ndata: "+json.dumps([self.row])+"\n\nevent: done\ndata: {}\n\n",
                validate=lambda *a:True)
        for s in ("credential","other","useCallback( repo:a"):
            with self.assertRaises(ReadFailure):explicit(s)
        self.assertFalse(self.urls)
        self.assertEqual(explicit("useCallback(")[0],"sourcegraph")
        self.assertEqual(len(self.urls),1)

    def test_upstream_limit_stops_retries(self):
        from execution_feedback import ReadSession
        calls=[]
        session=ReadSession()
        def call(entry):
            calls.append(entry["id"])
            return dict(content=[dict(type="text",text="""Unexpected token 'T', "Too Many R"... is not valid JSON""")])
        for _ in range(2):
            with self.assertRaises(ReadFailure) as error:
                session.run_read(self.plan,call,approve=lambda *a:True,validate=lambda *a:True)
            self.assertEqual(error.exception.reason,"rate_limited")
        self.assertEqual(calls,["grep-app"])
