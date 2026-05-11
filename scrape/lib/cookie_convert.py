#!/usr/bin/env python3
"""Convert a raw `Cookie:` header string to the EditThisCookie JSON array
format expected by Apify Skool scrapers.

Input  (stdin or argv[1]):
  "name1=value1; name2=value2; name3=..."

Output (stdout):
  [{"name": "name1", "value": "value1", "domain": ".skool.com", "path": "/"}, ...]

Usage:
  cat .secrets/skool-cookies.txt | python3 scrape/lib/cookie_convert.py
  python3 scrape/lib/cookie_convert.py "auth_token=...; foo=bar"
"""
import json
import sys


def parse(raw: str, domain: str = ".skool.com") -> list:
    raw = raw.strip()
    # Strip optional "Cookie: " prefix if user pasted the whole header line.
    if raw.lower().startswith("cookie:"):
        raw = raw.split(":", 1)[1].strip()
    pairs = []
    for chunk in raw.split(";"):
        chunk = chunk.strip()
        if not chunk or "=" not in chunk:
            continue
        name, value = chunk.split("=", 1)
        pairs.append({
            "name": name.strip(),
            "value": value.strip(),
            "domain": domain,
            "path": "/",
        })
    return pairs


if __name__ == "__main__":
    raw = sys.argv[1] if len(sys.argv) > 1 else sys.stdin.read()
    print(json.dumps(parse(raw)))
