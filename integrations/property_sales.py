"""Read a public price and time sample from one of five fixed local sources."""

import argparse
from http.client import HTTPSConnection
import json
import math
from pathlib import Path
import re
from urllib.parse import urlsplit

SOURCES = json.loads((Path(__file__).resolve().parents[1] / "guides/property-sales.json").read_text())
LIMIT = 64 * 1024


def extract(source, data):
    if not isinstance(data, dict) or "error" in data:
        raise ValueError("The publisher returned an error")
    features = data.get("features")
    if not isinstance(features, list) or not 1 <= len(features) <= 2:
        raise ValueError("Expected one or two public samples")
    rows = []
    for feature in features:
        attrs = feature.get("attributes") if isinstance(feature, dict) else None
        if not isinstance(attrs, dict) or set(attrs) != {source["price"], source["time"]}:
            raise ValueError("Unexpected fields")
        price, when = attrs[source["price"]], attrs[source["time"]]
        if type(price) not in (int, float) or not math.isfinite(price) or price <= 0:
            raise ValueError("Invalid price")
        if source["time_format"] == "calendar date":
            from datetime import date
            if not isinstance(when, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", when):
                raise ValueError("Missing calendar date")
            date.fromisoformat(when)
        elif type(when) is not int or (source["time_format"] == "year" and not 1000 <= when <= 9999):
            raise ValueError("Invalid time")
        rows.append(dict(price=price, time=when))
    return dict(source=source["source"], time_format=source["time_format"], samples=rows)


def read(area):
    source = SOURCES[area]
    url = urlsplit(source["url"])
    if (url.scheme != "https" or not re.fullmatch(r"services[0-9]*\.arcgis\.com", url.netloc)
            or not re.fullmatch(r"/[A-Za-z0-9]{16}/arcgis/rest/services/[A-Za-z0-9_.()-]+/FeatureServer/[0-9]+/query", url.path)):
        raise ValueError("Unknown source")
    conn = HTTPSConnection(url.netloc, timeout=12)
    try:
        conn.request("GET", url.path + "?" + url.query, headers={"Accept": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError(f"Source returned HTTP {response.status}")
        body = response.read(LIMIT + 1)
        if len(body) > LIMIT:
            raise ValueError("Response too large")
        return extract(source, json.loads(body))
    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("area", choices=sorted(SOURCES))
    print(json.dumps(read(parser.parse_args().area)))
