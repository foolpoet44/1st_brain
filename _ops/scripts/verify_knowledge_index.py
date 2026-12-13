#!/usr/bin/env python3
"""Rendered knowledge index vs _data/knowledge.json consistency check.

Fails the Pages build when:
- the data file or rendered page is missing;
- the page's data-count does not equal the JSON length;
- the newest document's date is not present in the rendered page.

This turns the old brittle grep into a real contract check.
"""
import json
import re
import sys
from pathlib import Path

DATA = Path("_data/knowledge.json")
HTML = Path("_site/knowledge/index.html")


def fail(message):
    print(f"::error::{message}")
    raise SystemExit(1)


def main():
    if not DATA.exists():
        fail(f"{DATA} not found")
    if not HTML.exists():
        fail(f"{HTML} not found")

    data = json.loads(DATA.read_text(encoding="utf-8"))
    doc = HTML.read_text(encoding="utf-8")

    match = re.search(r'id="knowledge-count"[^>]*data-count="(\d+)"', doc)
    if not match:
        match = re.search(r'data-count="(\d+)"', doc)
    if not match:
        fail("rendered index has no data-count attribute")

    page_count = int(match.group(1))
    if page_count != len(data):
        fail(f"count mismatch: page={page_count}, json={len(data)}")

    if data:
        latest = data[0]
        latest_date = latest.get("date") or ""
        if latest_date and latest_date not in doc:
            fail(f"latest date {latest_date} not found in rendered index")

    latest_date = data[0].get("date") if data else "n/a"
    print(f"knowledge index ok: {page_count} docs, latest {latest_date}")


if __name__ == "__main__":
    main()
