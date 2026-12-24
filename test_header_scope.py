import json
import unittest

from execution_feedback import _source_denied


class SourceScope(unittest.TestCase):
    def setUp(self):
        self.url = "https://example.org/news"
        self.entry = {"arguments": {"url": self.url}}
        self.response = dict(status=403, url=self.url, finalUrl=self.url, redirectCount=0,
                             headers=[{"name": "content-type", "value": "text/plain"}])

    def test_direct_header_response_is_origin_specific(self):
        result = {"content": [{"text": json.dumps(self.response)}]}
        self.assertTrue(_source_denied(self.entry, result))

    def test_ambiguous_error_stays_at_provider_scope(self):
        for change in (dict(finalUrl="https://example.net"), dict(url="https://example.net"),
                       dict(redirectCount=1), dict(redirectCount=False), dict(headers=None),
                       dict(status=429), dict(error="quota"), dict(status=401)):
            with self.subTest(change=change):
                value = {"structuredContent": dict(self.response, **change)}
                self.assertFalse(_source_denied(self.entry, value))
        self.assertFalse(_source_denied(self.entry, {"isError": True, "structuredContent": self.response}))
