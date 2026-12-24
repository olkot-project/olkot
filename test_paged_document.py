import unittest
from execution_feedback import run_read
from test_failover import route

class PartialPage(unittest.TestCase):
    def test_page_ranges(self):
        for start,end,total,expected in [(0,1200,3200,"second"), (5,500,500,"second"),
                                        (0,500,500,"first")]:
            text = f"Source: https://example.org/\nPart {start}-{end} of {total} characters. More text."
            plan = dict(route("first"), action="extract_page",fallback=route("second"))
            def invoke(r):
                return {"content":[{"type":"text","text":text if r["id"]=="first" else "full"}]}
            chosen,_ = run_read(plan, invoke, approve=lambda *a:True,validate=lambda *a:True)
            self.assertEqual(chosen,expected)
