import unittest
from response_check import meets_requirements


class ResultIdentity(unittest.TestCase):
    def check(self, rule, data, **args):
        return meets_requirements({"checks":[rule]}, {"arguments":args}, {"structuredContent":data})

    def test_asset(self):
        quotes = {"USD":{"price":5}}
        args = dict(coinId="bch-bitcoin-cash", quotes="USD")
        right = dict(id="bch-bitcoin-cash", symbol="BCH", quotes=quotes)
        self.assertTrue(self.check("price", right, **args))
        self.assertFalse(self.check("price", right, coinId=args["coinId"], quotes=["USD"]))
        for other in (dict(id="btc-bitcoin"), dict(symbol="BTC"), dict(quotes={"CAD":{"price":5}})):
            self.assertFalse(self.check("price", {**right, **other}, **args))

    def test_ocr(self):
        for text in ("No text detected", "https://example.org/file.png", "Error: OCR failed", "---"):
            self.assertFalse(self.check("ocr_text", {"text":text}))
        self.assertTrue(self.check("ocr_text", {"text":"A9"}))

    def test_license(self):
        self.assertFalse(self.check("license", {"description":"An MIT example", "license":"NOASSERTION"}))
        self.assertTrue(self.check("license", {"license":{"spdx_id":"MIT"}}))
        self.assertTrue(self.check("license", {"path":"LICENSE", "content":
            "Redistribution and use in source and binary forms, with or\nwithout modification, are permitted provided that the following conditions are met."}))
