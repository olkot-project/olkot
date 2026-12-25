import json
import unittest
from test_failover import route
from execution_feedback import ReadFailure,run_read
from package_index import index_url,read_index

class Index(unittest.TestCase):
    def test_exact_release(self):
        self.assertIsNone(index_url("get_package_dependencies",dict(name="test",version="latest")))
        self.assertIsNone(index_url("get_package_dependencies",dict(name="../foo",version="1.1")))
        self.assertIsNone(index_url("get_npm_dependencies",dict(url="https://example.org/npm/sample/2.1.0")))

    def test_use_separate_snapshot_on_outage(self):
        for npm in (True,False):
            action="get_npm_dependencies" if npm else "get_package_dependencies"
            args=dict(url="https://registry.npmjs.org/widgets/1.0.1") if npm else dict(name="Widgets",version="1.0.1")
            url=index_url(action,args)
            name,tool=("eat-sleep-code-toolbox","fetch_as_markdown") if npm else ("endtext","fetch_text")
            backup=dict(route(name),arguments=dict(url=url),tool=tool,dependency="shared_source")
            plan=dict(route("first"),arguments=args,action=action,checks=["dependencies"],fallback=backup)
            doc=dict(npm=dict(dependencies=dict(dependencies=[]))) if npm else dict(pypi=dict(dependencies=[]))
            result=dict(url=url,status=200,final_url=url,truncated=False)
            result["markdown" if npm else "text"]=json.dumps(doc)
            def attempt(**changes):
                def invoke(e):
                    if e['id']=="first":
                        raise ReadFailure("source_unavailable")
                    return dict(content=[dict(type="text",text=json.dumps(dict(result,**changes)))])
                return run_read(plan,invoke,approve=lambda *a:True,validate=lambda *a:True)
            self.assertEqual(attempt()[0],name)
            for bad in (dict(status=404),dict(final_url=url+"1"),dict(truncated=True),dict(markdown="{}",text="{}")):
                with self.assertRaises(ReadFailure):
                    attempt(**bad)
            backup['arguments']['url']=url.replace('1.0.1','2.0.0')
            with self.assertRaises(ReadFailure):
                attempt()
