#!/usr/bin/env python3
"""Check an identify report before it is published.

Usage: python3 check-report.py <index.html>

Fails (exit 1, one line per problem) when:
- the <script type="application/json" id="site-identity"> element is
  missing, does not parse, has another schema_version or other top-level keys;
- a hex or rgb() colour shown in the visible part (the <body> without its
  <script> and <style> elements) is not in the JSON;
- a font family from the JSON is not shown in the visible part;
- the block cards (elements with data-block="<index>") do not match the
  JSON blocks one to one;
- the file contains a local absolute path (/Users/, /home/, /tmp/, ...).

Standard library only.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

KEYS = ["schema_version", "source", "colors", "states", "typography", "shape",
        "header", "footer", "blocks", "left_out", "taxonomies", "meta",
        "provenance", "caveats"]
JSON_RE = re.compile(
    r'<script\s+type="application/json"\s+id="site-identity"\s*>(.*?)</script>',
    re.S | re.I)
HEX_RE = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-fA-F])")
RGB_RE = re.compile(r"rgba?\(\s*(\d{1,3})\s*[, ]\s*(\d{1,3})\s*[, ]\s*(\d{1,3})")
PATH_RE = re.compile(r"(/Users/|/home/|/private/|/var/folders/|/tmp/|[A-Z]:\\\\Users\\\\)")


def norm_hex(h: str) -> str:
    h = h.lower().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return "#" + h


def colours(text: str) -> set[str]:
    found = {norm_hex(m.group(1)) for m in HEX_RE.finditer(text)}
    for r, g, b in RGB_RE.findall(text):
        found.add("#{:02x}{:02x}{:02x}".format(*(min(int(v), 255) for v in (r, g, b))))
    return found


def visible_part(html: str) -> str:
    m = re.search(r"<body[^>]*>(.*)</body>", html, re.S | re.I)
    body = m.group(1) if m else html
    return re.sub(r"<(script|style)\b.*?</\1\s*>", "", body, flags=re.S | re.I)


def check(html: str) -> list[str]:
    problems: list[str] = []
    m = JSON_RE.search(html)
    if not m:
        return ['no <script type="application/json" id="site-identity"> element']
    try:
        data = json.loads(m.group(1))
    except json.JSONDecodeError as exc:
        return [f"site-identity JSON does not parse ({exc}); escape '</' as '<\\/' in text"]
    if data.get("schema_version") != "0.1":
        problems.append(f"schema_version is {data.get('schema_version')!r}, expected '0.1'")
    if list(data) != KEYS:
        problems.append(f"top-level keys {list(data)} differ from {KEYS}")

    in_json = colours(m.group(1))
    shown = visible_part(html)
    for c in sorted(colours(shown) - in_json):
        problems.append(f"colour {c} is shown but not in the JSON")

    text = re.sub(r"<[^>]+>", " ", shown).lower()
    for fam in (data.get("typography") or {}).get("families") or []:
        name = str(fam.get("family", "")).strip()
        if name and name.lower() not in text:
            problems.append(f"font family {name!r} is in the JSON but not shown")

    blocks = data.get("blocks") or []
    want = sorted(str(b.get("index")) for b in blocks)
    got = sorted(re.findall(r'data-block="([^"]+)"', shown))
    if want != got:
        problems.append(f"block cards data-block={got} do not match JSON block indexes {want}")

    for p in sorted(set(PATH_RE.findall(html))):
        problems.append(f"local absolute path {p!r} in the report; use relative names")
    return problems


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    problems = check(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for p in problems:
        print(p)
    print("OK" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
