#!/usr/bin/env python3
"""Checks articles (format: README.md) with the check AC's worker runs on the articles it writes
(orchestrator/app/articlecheck.py), and that each figure exists. With --api=URL it also checks the
technology and the links against the records the API exports, as the site does.

    python3 articles/check_articles.py [--api=URL] [ARTICLE.md ...]

Without files it checks every article. Exit 1 on an error; warnings are printed and pass.
"""
import importlib.util
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "articlecheck", os.path.join(HERE, "..", "orchestrator", "app", "articlecheck.py"))
articlecheck = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(articlecheck)


def known_codes(api: str) -> set:
    with urllib.request.urlopen(api.rstrip("/") + "/graph/export?candidates=true", timeout=120) as f:
        g = json.load(f)
    return ({i["code"] for i in g.get("implementations") or []}
            | {"cap:" + c["code"] for c in g.get("capabilities") or []})


def check_file(path: str, known: set | None = None) -> dict:
    text = open(path, encoding="utf-8").read()
    code = os.path.basename(path)[:-3]
    res = articlecheck.check(text, code, None, known)
    if known is not None and code not in known:
        res["errors"].append(f"no technology {code!r} in the graph")
    for n, line in enumerate(text.splitlines(), 1):
        for target in articlecheck.FIGURE.findall(line):
            if not os.path.isfile(os.path.join(os.path.dirname(path), target)):
                res["errors"].append(f"line {n}: figure {target} not found")
    return res


def main(argv: list) -> int:
    api = next((a.split("=", 1)[1] for a in argv if a.startswith("--api=")), None)
    files = [a for a in argv if not a.startswith("--")] or sorted(
        os.path.join(HERE, f) for f in os.listdir(HERE) if f.endswith(".md") and f != "README.md")
    known = known_codes(api) if api else None
    failed = 0
    for path in files:
        res = check_file(path, known)
        for e in res["errors"]:
            print(f"ERROR {os.path.basename(path)}: {e}")
        for w in res["warnings"]:
            print(f"WARNING {os.path.basename(path)}: {w}")
        failed += bool(res["errors"])
    print(f"{len(files)} articles, {failed} with errors")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
