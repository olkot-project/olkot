from unittest import TestCase
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from integrations import property_sales as sales


class PropertySales(TestCase):
    def test_all_examples_are_bounded_and_public(self):
        self.assertEqual(len(sales.SOURCES), 5)
        for item in sales.SOURCES.values():
            url = urlsplit(item["url"])
            params = parse_qs(url.query)
            self.assertEqual(set(params), {"where", "f", "outFields", "resultRecordCount", "returnGeometry"})
            self.assertEqual(params["returnGeometry"], ["false"])
            self.assertEqual(params["resultRecordCount"], ["2"])
            self.assertEqual(params["outFields"], [item["price"] + "," + item["time"]])
            self.assertNotRegex(params["outFields"][0].lower(), "addr|name|owner")
            when = {"calendar date":"2025-01-02", "year":2025, "epoch ms":1735776000000}[item["time_format"]]
            attrs = {item["price"]:100000, item["time"]:when}
            rows = sales.extract(item, {"features":[{"attributes":attrs}]})
            self.assertEqual(rows["samples"], [dict(price=100000, time=when)])

    def test_reject_error_unexpected_fields_and_bad_data(self):
        item = sales.SOURCES["denver"]
        bad = [{}, {"SALE_PRICE":0, "SALE_YEAR":2019}, {"SALE_PRICE":10, "SALE_YEAR":True},
               {"SALE_PRICE":3, "SALE_YEAR":2024, "OWNER":"unexpected"},
               {"SALE_PRICE":float("nan"), "SALE_YEAR":2020}]
        for data in [{"error":{}}, {"features":[]}] + [{"features":[{"attributes":a}]} for a in bad]:
            with self.assertRaises(ValueError):
                sales.extract(item, data)

    def test_no_arbitrary_destinations(self):
        with patch.object(sales, "HTTPSConnection") as connect:
            with self.assertRaises(KeyError):
                sales.read("https://example.com")
            with patch.dict(sales.SOURCES["detroit"], url="https://example.com"):
                with self.assertRaises(ValueError):
                    sales.read("detroit")
            connect.assert_not_called()
