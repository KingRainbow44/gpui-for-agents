#!/usr/bin/env python3
"""Extract ```rust / ```rs blocks (not rust,ignore) into examples/ for cargo; copies load_theme.rs too."""
# An app's assets/fonts/<slug>/ is the skill's fonts/<slug>/, so include_bytes! compiles from here.
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
OUT = HERE / "examples"
PRELUDE = "#![allow(unused, dead_code)]\nuse gpui_kit::*;\nuse gpui_kit::prelude::*;\n\n"
SOURCES = [SKILL / "SKILL.md", *sorted((SKILL / "references").glob("*.md")),
           *sorted((SKILL / "systems").glob("*/DESIGN.md")), *sorted((SKILL / "templates").glob("*.md"))]

shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir()
count = 0
for doc in SOURCES:
    stem = doc.relative_to(SKILL).with_suffix("").as_posix().replace("/", "_").replace("-", "_").replace(".", "_")
    n = 0
    lines = doc.read_text().splitlines()
    i = 0
    while i < len(lines):
        m = re.match(r"^```(\S*)", lines[i])
        if m and lines[i].strip() != "```":
            lang = m.group(1)
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            body = "\n".join(lines[i + 1:j])
            i = j
            if lang in ("rust", "rs"):
                n += 1
                if not re.search(r"^\s*(pub\s+)?(async\s+)?fn main\s*\(", body, re.M):
                    body += "\n\nfn main() {}\n"
                (OUT / f"{stem}_{n}.rs").write_text(PRELUDE + body.replace('"../assets/fonts/', '"../../fonts/') + "\n")
                count += 1
        i += 1

template = (SKILL / "templates" / "load_theme.rs").read_text()
template = template.replace('include_str!("../themes/theme.json")',
                            'include_str!("../../systems/tasteful/theme.json")')
template = template.replace('"../assets/fonts/', '"../../fonts/')
(OUT / "templates_load_theme.rs").write_text("#![allow(unused, dead_code)]\n" + template)
print(f"generated {count + 1} examples")
