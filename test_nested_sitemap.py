import unittest
from response_check import response_failure

class SitemapResponse(unittest.TestCase):
    def test_report_rejects_refusal(self):
        failed = {"report":{"files":[{"status":403,"error":"http"}],"discoveredPages":0}}
        self.assertEqual(response_failure(failed,public_fetch=True),"bad_result")
        self.assertIsNone(response_failure({"report":{"files":[{"status":200}],"discoveredPages":8}},public_fetch=True))
