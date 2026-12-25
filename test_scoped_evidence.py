import json
import unittest
from response_check import meets_requirements


class ScopedEvidence(unittest.TestCase):
    def test_global_open_source_link_is_not_a_pr(self):
        def valid(text):
            return meets_requirements({"action":"list_open_pull_requests"},
                                      {"arguments":{"url":"https://github.com/demo/docs/pulls"}},
                                      {"structuredContent":{"markdown":text}})
        self.assertFalse(valid("Open source #51 /demo/docs/pull/51"))
        self.assertFalse(valid("3 open entries /other/docs/pull/51"))
        self.assertTrue(valid("3 Open 15 Closed [Update](/demo/docs/pull/51)"))

    def test_http_status_is_not_workflow_state(self):
        def valid(data):
            return meets_requirements({"checks":["builds"]},
                    {"arguments":{"url":"https://api.github.com/repos/test/sample/actions/runs?per_page=3"}},
                    {"structuredContent":{"status":200,"text":json.dumps(data)}})
        self.assertFalse(valid({"workflow_runs":[]}))
        self.assertFalse(valid({"workflow_runs":[{"id":21}]}))
        self.assertTrue(valid({"workflow_runs":[{"id":123,"status":"in_progress"}]}))
