"""Only an explicit HTTPS origin is valid for the public site and remote adapter."""

import re
from urllib.parse import urlsplit


def https_origin(value):
    if not re.fullmatch(r"https://[a-zA-Z0-9.-]+(?::[0-9]+)?/?", value):
        raise ValueError("Expected https://hostname with optional port")
    parsed = urlsplit(value)
    if (
        not parsed.hostname
        or parsed.port == 0
        or any(
            not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", part)
            for part in parsed.hostname.split(".")
        )
    ):
        raise ValueError("Invalid public origin")
    return "https://" + parsed.hostname + (f":{parsed.port}" if parsed.port not in (None, 443) else "")
