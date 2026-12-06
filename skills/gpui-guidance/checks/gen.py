#!/usr/bin/env python3
"""Write the rules' Good ```rust blocks to examples/ for cargo and parse their ```toml blocks."""
import re
import shutil
import sys
from pathlib import Path

try:
    import tomllib
except ImportError:
    tomllib = None

HERE = Path(__file__).resolve().parent
RULES = HERE.parent / "rules"
OUT = HERE / "examples"
# Exactly the two imports SKILL.md tells readers every snippet assumes; add nothing here.
PRELUDE = "#![allow(unused, dead_code)]\nuse gpui_kit::*;\nuse gpui_kit::prelude::*;\n\n"
# `use gpui_kit::*` brings GPUI's `test` macro in, which shadows `#[test]` inside test fns.
TEST_PRELUDE = "#![allow(unused, dead_code)]\n\n"
FENCE = re.compile(r"^(\s*)(`{3,}|~{3,})([^`]*)$")


def blocks(path):
    """Yield (info tags, section, body, line) for every fenced block in a markdown file."""
    lines = path.read_text().splitlines()
    section = ""
    i = 0
    while i < len(lines):
        m = FENCE.match(lines[i])
        if not m:
            if lines[i].startswith("## "):
                section = lines[i][3:].strip()
            i += 1
            continue
        indent, fence = len(m[1]), m[2]
        close = re.compile(rf"\s*{re.escape(fence[0])}{{{len(fence)},}}\s*")
        j = i + 1
        while j < len(lines) and not close.fullmatch(lines[j]):
            j += 1
        if j == len(lines):
            sys.exit(f"{path}:{i + 1}: unclosed code fence")
        body = "\n".join(re.sub(rf"^ {{0,{indent}}}", "", line) for line in lines[i + 1:j])
        yield re.split(r"[\s,]+", m[3].strip().lower()), section, body, i + 1
        i = j + 1


shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir()
generated = skipped = tomls = 0
for rule in sorted(RULES.glob("*.md")):
    n = 0
    for tags, section, body, line in blocks(rule):
        if tags[0] not in ("rust", "toml"):
            continue
        if section == "Bad" or "ignore" in tags:
            skipped += tags[0] == "rust"
            continue
        if tags[0] == "toml":
            if tomllib is None:
                continue
            try:
                tomllib.loads(body)
            except tomllib.TOMLDecodeError as e:
                sys.exit(f"{rule}:{line}: invalid TOML: {e}")
            tomls += 1
            continue
        n += 1
        code = body
        if not re.search(r"^\s*(pub\s+)?(async\s+)?fn main\s*\(", code, re.M):
            code += "\n\nfn main() {}\n"
        name = rule.stem.replace("-", "_") + f"_{n}"
        prelude = TEST_PRELUDE if "gpui_kit::test]" in code else PRELUDE
        (OUT / f"{name}.rs").write_text(prelude + code + "\n")
        generated += 1
toml_note = f"parsed {tomls} TOML blocks" if tomllib else "TOML not parsed (needs Python 3.11)"
print(f"generated {generated} examples, skipped {skipped} rust blocks (Bad or ignore), {toml_note}")
if not generated:
    sys.exit(f"no rust examples found under {RULES}")
