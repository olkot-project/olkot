import unittest
from response_check import response_failure


class Envelope(unittest.TestCase):
    def test_free_daily_quota(self):
        msg = {"content":[{"text":"Free daily limit reached (20 calls/day without a key)."}]}
        self.assertEqual(response_failure(msg),"rate_limited")

    def test_exhausted_allowance(self):
        for value in ({"error": "Free quota exhausted. Resets tomorrow"},
                      {"content":[{"text":'{"error":"Free quota exhausted"}'}]},
                      {"content":[{"text":"Free quota exhausted"}]}):
            self.assertEqual(response_failure(value), "rate_limited")
        self.assertIsNone(response_failure({"content":[{"text":"Docs explain free quota exhausted examples."}]}))

    def test_wrapped(self):
        for text, expected in [
            ('{"status":403,"markdown":"rate limit exceeded"}', "rate_limited"),
            ('{"status":401}', "auth_required"),
            ('{"status_code":503}', "bad_result"),
            ('{"valid":false,"issues":["missing id"]}', None),
            ('{"status":200,"markdown":"HTTP 401"}', None),
        ]:
            self.assertEqual(response_failure({"content": [{"text": text}]}), expected)
        self.assertEqual(response_failure({"error": {"code": -32602}}), "bad_arguments")
        self.assertEqual(response_failure({"content": []}), "bad_result")

    def test_diagnostics_are_results(self):
        value = {
            "content": [
                {"text": '{"valid":false,"error":{"message":"unexpected comma"}}'}
            ]
        }
        self.assertIsNone(response_failure(value))
        value["isError"] = True
        self.assertEqual(response_failure(value), "bad_result")
        value["content"][0]["text"] = "This source's daily free allowance is exhausted."
        self.assertEqual(response_failure(value), "rate_limited")

    def test_only_classify_provider_errors_for_web_reads(self):
        for text, expected in [
            ("example.org answered 403.", "auth_required"),
            ("HTTP 429", "rate_limited"),
            (
                "Content at https://example.org/doc could not be retrieved.",
                "bad_result",
            ),
            ('{"truncated":true,"markdown":"incomplete"}', "bad_result"),
        ]:
            msg = {"content": [{"type": "text", "text": text}]}
            self.assertEqual(response_failure(msg, public_fetch=True), expected)
            self.assertIsNone(response_failure(msg))

    def test_reader_rejection_cannot_be_treated_as_content(self):
        for text in [
            "Access to https://example.org/a is disallowed by robots.txt.",
            "The robots.txt of example.org asks programs like ours to leave this page alone.",
            "example.org turned our reader away with an error 403.",
            '{"markdown":"","pages":1,"ocr_used":true}',
        ]:
            with self.subTest(text=text):
                msg = {"content": [{"type": "text", "text": text}]}
                self.assertEqual(response_failure(msg, public_fetch=True), "bad_result")
                self.assertIsNone(response_failure(msg))

    def test_sitemap_requires_successful_fetch_even_when_report_is_valid(self):
        for status, ok, expected in [(403, False, "bad_result"), (200, True, None)]:
            report = {"mode":"sitemap", "files":[{"ok":ok, "status":status, "entries":0}]}
            import json
            value = {"content":[{"text":json.dumps(report)}]}
            self.assertEqual(response_failure(value, public_fetch=True), expected)
            self.assertIsNone(response_failure(value))
