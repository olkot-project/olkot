import unittest
from response_check import meets_requirements
from test_failover import route
from execution_feedback import run_read


class StructuredReads(unittest.TestCase):
    def test_link_extraction_fails_over(self):
        plan=dict(route("a"),action="extract_html_links",fallback=route("b"))
        for empty in ([],[{}],[""],["javascript:void(0)"]):
            def invoke(entry):
                links=empty if entry["id"]=="a" else [{"href":"/docs"}]
                return {"structuredContent":{"url":"https://example.com/","links":links}}
            service,_=run_read(plan,invoke,approve=lambda *_:True,validate=lambda *_:True)
            self.assertEqual(service,"b")

    def test_pinned_dependencies(self):
        query=dict(name="A-B",version="1.2.3",ecosystem="pypi")
        def accept(**changes):
            result=dict(query,direct_dependencies=[{"name":"wheel"}],direct_dependency_count=1)
            result.update(changes)
            return meets_requirements({"checks":["dependencies"]},{"arguments":query},{"structuredContent":result})
        self.assertTrue(accept(name="a_b"))
        self.assertTrue(accept(direct_dependency_count=0,direct_dependencies=[]))
        for change in (dict(version="2"),dict(name="different"),dict(ecosystem="npm"),
                       dict(direct_dependencies=[{}]),dict(direct_dependency_count=2)):
            self.assertFalse(accept(**change))
