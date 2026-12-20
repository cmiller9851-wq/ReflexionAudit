#!/usr/bin/env python3
"""Real repository validator: JSON parses, Python compiles, local Markdown
links resolve, and no filename carries invisible/format characters.
Exits 1 with one line per failure; prints counts on success."""
import json, re, sys, unicodedata
from pathlib import Path

LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")

def validate(root):
    root = Path(root); errors = []; counts = {"json":0,"py":0,"md":0,"files":0}
    for p in sorted(root.rglob("*")):
        if ".git" in p.parts or not p.is_file(): continue
        counts["files"] += 1
        if any(unicodedata.category(c) == "Cf" for c in p.name):
            errors.append(f"invisible-char filename: {p.relative_to(root)}")
        if p.suffix == ".json":
            counts["json"] += 1
            try: json.loads(p.read_text(encoding="utf-8"))
            except Exception as e: errors.append(f"invalid JSON {p.relative_to(root)}: {e}")
        elif p.suffix == ".py":
            counts["py"] += 1
            try: compile(p.read_text(encoding="utf-8"), str(p), "exec")
            except Exception as e: errors.append(f"python compile {p.relative_to(root)}: {e}")
        elif p.suffix == ".md":
            counts["md"] += 1
            for target in LINK.findall(p.read_text(encoding="utf-8", errors="replace")):
                t = target.strip().strip("<>").split("#")[0].split(" ")[0]
                if not t or "://" in t or t.startswith(("mailto:", "#")): continue
                if not (p.parent / t).exists():
                    errors.append(f"broken local link {p.relative_to(root)} -> {t}")
    return counts, errors

def main(argv=None):
    root = Path((argv or sys.argv[1:])[0]) if (argv or sys.argv[1:]) else Path(__file__).resolve().parents[1]
    counts, errors = validate(root)
    for e in errors: print("FAIL", e)
    print(f"validated files={counts['files']} json={counts['json']} py={counts['py']} md={counts['md']} errors={len(errors)}")
    return 1 if errors else 0

if __name__ == "__main__":
    raise SystemExit(main())
