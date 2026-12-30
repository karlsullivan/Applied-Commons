#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Turn a reviewed draft made with the pack model tool into its release, after the maintainer's decision.

    python3 packs/release.py PACK_DIR RELEASE.json

RELEASE.json: {"date": "2026-12-30", "review": "pack review job 3438, approve", "reviewed_manifest_sha256": "...",
"function": "...", "keywords": [...], "rating": ["line on the nameplate", ...], "limitations": [...]}

Writes the nameplate, okh.yml, pack.html and the manifest's status, and replaces the draft stamp on the drawings.
The status lines in README.md, CHANGELOG.md and engineering/review.md are written by hand first. Print pack.html to
pack.pdf in the pack folder and run it again: the manifest then lists the PDF. Changes no design, calculation,
material or test: it stops if the results differ. Python standard library only.
"""
import csv
import hashlib
import html
import io
import json
import os
import re
import subprocess
import sys

STAMP = "DRAFT: not released for construction."
CSS = ("body{font-family:DejaVu Sans,Arial,sans-serif;max-width:1100px;margin:auto;padding:1em;color:#111;line-height:1.45}"
       ".banner{background:#c00000;color:#fff;padding:.7em 1em;font-weight:bold}"
       "table{border-collapse:collapse;margin:.6em 0;font-size:.85em}td,th{border:1px solid #999;padding:.25em .4em;vertical-align:top}"
       "th{background:#eee}figure{margin:1em 0}figure svg{width:100%;height:auto;border:1px solid #ccc}"
       "code{background:#f2f2f2;padding:0 .2em}section{border-top:2px solid #333;margin-top:2em}"
       "@media print{.banner{color:#c00000;background:none;border:2px solid #c00000}section{page-break-before:always}"
       "figure{page-break-inside:avoid}figure svg{max-height:240mm}}")
DOCS = (("basis", "Design basis", "design-basis.md"), ("materials", "Materials", ""), ("assembly", "Assembly", "construction/instructions.md"),
        ("calc", "Calculations", "engineering/calculations/results.md"), ("risk", "Risk assessment", "engineering/risk-assessment.md"),
        ("review", "Review", "engineering/review.md"), ("commissioning", "Commissioning", "commissioning/acceptance-tests.md"),
        ("operation", "Operating guide", "operation/operating-guide.md"), ("maintenance", "Maintenance", "operation/maintenance.md"),
        ("economics", "Economics", "economics/productive-economics.md"), ("evidence", "Evidence", "evidence/README.md"),
        ("sources", "Sources", "sources/sources.md"), ("selection", "Design selection", "sources/selection.md"),
        ("attribution", "Attribution", "ATTRIBUTION.md"), ("changelog", "Change log", "CHANGELOG.md"), ("licence", "Licence", "LICENSE.md"))


def md_to_html(md):
    out, para, lst, table = [], [], None, []

    def inline(s):
        s = html.escape(s, quote=False)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
        s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: '<a href="%s">%s</a>' % (m.group(2), m.group(1)), s)
        return s

    def flush():
        nonlocal para, lst, table
        if para:
            out.append("<p>%s</p>" % inline(" ".join(para)))
            para = []
        if lst:
            tag, items = lst
            out.append("<%s>%s</%s>" % (tag, "".join("<li>%s</li>" % inline(i) for i in items), tag))
            lst = None
        if table:
            rows = [r for r in table if not re.match(r"^\|[\s:|-]+\|$", r)]
            cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
            body = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in r) for r in cells[1:])
            out.append("<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % (
                "".join("<th>%s</th>" % inline(c) for c in cells[0]), body))
            table = []
    code = None  # the lines of an open ``` block
    for line in md.splitlines():
        if line.startswith("```"):
            if code is None:
                flush()
                code = []
            else:
                out.append("<pre>%s</pre>" % html.escape("\n".join(code), quote=False))
                code = None
            continue
        if code is not None:
            code.append(line)
            continue
        if line.startswith("|"):
            if not table:
                flush()
            table.append(line)
            continue
        elif table:
            flush()
        m = re.match(r"^(#{1,4}) (.*)", line)
        if m:
            flush()
            n = len(m.group(1)) + 1
            out.append("<h%d>%s</h%d>" % (n, inline(m.group(2)), n))
            continue
        m = re.match(r"^\s*(- |\d+\. )(.*)", line)
        if m:
            tag = "ol" if m.group(1)[0].isdigit() else "ul"
            if para:
                flush()
            if lst and lst[0] != tag:
                flush()
            if not lst:
                lst = (tag, [])
            lst[1].append(m.group(2))
            continue
        if lst and line.startswith("   ") and line.strip():
            lst[1][-1] += " " + line.strip()
            continue
        if not line.strip():
            flush()
            continue
        if lst:
            flush()
        para.append(line.strip())
    flush()
    return "\n".join(out)


def csv_html(text):
    rows = list(csv.reader(io.StringIO(text)))
    head = "".join("<th>%s</th>" % html.escape(c) for c in rows[0])
    body = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % html.escape(c) for c in r) for r in rows[1:])
    return "<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % (head, body)


def cost_line(c):
    known = "%.2f EUR" % c["known_total_eur"]
    if c.get("complete"):
        return "%s (%s, prices checked %s)." % (known, c["region"], c["price_date"])
    n = c["unknown_items"]
    return "Total unknown: %s for the priced lines, plus %d line%s without a price (%s). %s, prices checked %s." % (
        known, len(n), "" if len(n) == 1 else "s", ", ".join(n), c["region"], c["price_date"])


def nameplate(man, rel):
    e = lambda s: html.escape(s, quote=False)  # noqa: E731
    meta = html.escape(json.dumps({"dims": {}, "figure": "nameplate", "pack": man["id"],
                                   "parameters_sha256_12": man["parameters_sha256_12"], "revision": man["revision"]}))
    rows = [(11, 5.0, "%s revision %s" % (man["id"], man["revision"]), ' font-weight="bold"'), (17, 3.2, man["title"], "")]
    y = 24.0
    for line in rel["rating"]:
        rows.append((y, 2.5, line, ""))
        y += 4.2
    if y > 40.5:
        raise SystemExit("the nameplate has room for four rating lines")
    rows += [(41, 2.5, "Licence: %s. Applied Commons." % man["licences"]["hardware"], ""), (47, 2.8, "Maker: ______________________", ""),
             (53, 2.8, "Build date: __________________", ""),
             (59, 2.3, "https://karlsullivan.github.io/Applied-Commons/engineering-%s.html" % man["id"].lower(), ""),
             (64, 2.3, "Released %s." % rel["date"], ' font-weight="bold"')]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="120mm" height="70mm" viewBox="0 0 120 70" '
            'font-family="DejaVu Sans,Arial,sans-serif" fill="#111">\n<title>%s revision %s nameplate</title>\n<metadata id="ac-pack">%s</metadata>\n'
            '<rect x="2" y="2" width="116" height="66" fill="none" stroke="#111" stroke-width="0.5"/>\n%s\n</svg>\n') % (
        man["id"], man["revision"], meta, "\n".join('<text x="6" y="%g" font-size="%g"%s>%s</text>' % (y, s, x, e(t)) for y, s, t, x in rows))


def okh(man, rel):
    q = lambda s: '"%s"' % s.replace('"', "'")  # noqa: E731
    v, d = man["variant"], man["deliverables"]
    many = lambda xs: "[%s]" % ", ".join(q(x) for x in xs)  # noqa: E731
    return "\n".join([
        "# Open Know-How manifest (IoPA OKH v1). Generated by packs/release.py; do not edit.",
        'okhv: "1.0"', "name: " + q(man["title"]),
        "repo: " + q("https://github.com/karlsullivan/Applied-Commons/tree/main/packs/%s/%s" % (man["id"], man["revision"])),
        "version: " + q(man["revision"]), "development-stage: " + q("released %s, not yet physically tested" % rel["date"]),
        "license:", "  hardware: " + q(man["licences"]["hardware"]), "  documentation: " + q(man["licences"]["documentation"]),
        'licensor: "Applied Commons"', 'documentation-language: "en"', "function: " + q(rel["function"]),
        "keywords: " + many(rel["keywords"]), "bom: " + q(d["bom"]), "manufacturing-instructions: " + q(d["instructions"]),
        "user-manual: " + q(d["operation"]), "design-files: " + many(d["cad"] + ["design/model.json", "design/parameters.json"]),
        "standard-compliance: " + many(man["standards"]),
        "outer-dimensions-mm: " + q("%s x %s x %s" % (v["length"], v["width"], v["height"])), "cost-eur: " + q(cost_line(man["cost"]))]) + "\n"


def pack_html(man, rel, read, figures):
    strip = lambda s: re.sub(r"^<\?xml[^>]*>\s*", "", s)  # noqa: E731
    fig = lambda p: "<figure>%s<figcaption>%s</figcaption></figure>" % (strip(read(p)), html.escape(p))  # noqa: E731
    sec = ['<section id="drawings"><h1>Drawings</h1>%s</section>' % "".join(
        fig(p) for p in man["deliverables"]["drawings"] + ["design/drawings/nameplate.svg"])]
    for anchor, title, path in DOCS:
        if anchor == "materials":
            body = "".join("<h2>%s</h2>%s" % (t, csv_html(read("materials/%s.csv" % f))) for t, f in (
                ("Bill of materials", "bom"), ("Cut list", "cut-list"), ("Stock plan", "stock-plan"), ("Tools (reusable, not in the BOM)", "tools")))
            body += "<p>%s</p>" % html.escape(cost_line(man["cost"])) + md_to_html(read("materials/procurement.md"))
        else:
            body = md_to_html(read(path))
        if anchor == "assembly":
            body += "<h2>Step figures</h2>" + "".join(fig(p) for p in figures)
        sec.append('<section id="%s"><h1>%s</h1>%s</section>' % (anchor, title, body))
    nav = " | ".join('<a href="#%s">%s</a>' % x for x in [("summary", "Summary"), ("drawings", "Drawings")] + [d[:2] for d in DOCS])
    return ('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            "<title>%s revision %s: %s</title><style>%s</style></head><body>\n"
            '<div class="banner" role="alert">RELEASED %s after independent review; not yet physically tested: run the acceptance tests on the '
            "first build and record them.</div>\n<nav>%s</nav>\n<section id=\"summary\">%s</section>\n%s\n"
            "<p>Offline copy: this file needs no network. Editable sources are in the pack folder; file hashes are in manifest.json.</p>"
            "</body></html>\n") % (man["id"], man["revision"], html.escape(man["title"]), CSS, rel["date"], nav, md_to_html(read("README.md")), "\n".join(sec))


def main(argv):
    if len(argv) != 3:
        raise SystemExit(__doc__)
    pack, rel = os.path.abspath(argv[1]), json.load(open(argv[2], encoding="utf-8"))

    def read(p):
        with open(os.path.join(pack, p), encoding="utf-8") as f:
            return f.read()

    def write(p, text):
        with open(os.path.join(pack, p), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    raw = read("manifest.json")
    man = json.loads(raw)
    status = man["status"]
    first = status["release"] == "draft"
    if first and hashlib.sha256(raw.encode("utf-8")).hexdigest() != rel["reviewed_manifest_sha256"]:
        raise SystemExit("this is not the revision that was reviewed")
    own = "%s revision %s" % (man["id"], man["revision"])
    for p, words in (("README.md", "RELEASED " + rel["date"]), ("CHANGELOG.md", "released (%s)" % rel["date"]), ("engineering/review.md", "released " + rel["date"])):
        if words not in read(p):
            raise SystemExit("%s does not say %r: write its status line first" % (p, words))
    before = read("engineering/calculations/results.json")
    tool = read("tools/model.py")
    if first:
        if tool.count(STAMP) != 1:
            raise SystemExit("tools/model.py does not carry the draft stamp once")
        write("tools/model.py", tool.replace(STAMP, "Released %s. Not yet physically tested." % rel["date"]))
    for cmd in (["tools/model.py", ".", "--write"], ["tools/figures.py", "."], ["engineering/calculations/calc.py", "."]):
        subprocess.run([sys.executable, "-B"] + cmd, cwd=pack, check=True, stdout=subprocess.DEVNULL)
    if read("engineering/calculations/results.json") != before:
        raise SystemExit("the calculations give other results than the reviewed ones")
    d = man["deliverables"]
    d.update(nameplate="design/drawings/nameplate.svg", offline="pack.html", okh="okh.yml", printable_pdf="pack.pdf")
    status.update(release="released", build_ready=True, blockers=[], limitations=rel["limitations"],
                  released={"by": "maintainer", "date": rel["date"], "review": rel["review"]})
    write("design/drawings/nameplate.svg", nameplate(man, rel))
    write("okh.yml", okh(man, rel))
    write("pack.html", pack_html(man, rel, read, d["assembly_views"]))
    for f in ("pack.html",) + tuple(d["drawings"]) + tuple(d["assembly_views"]):
        if STAMP in read(f) or own not in read(f):
            raise SystemExit("%s still carries the draft stamp, or not the revision" % f)
    old = {f["path"]: f for f in man["files"]}
    new = {"design/drawings/nameplate.svg": ("CERN-OHL-S-2.0", "derived"), "okh.yml": ("CC-BY-SA-4.0", "derived"),
           "pack.html": ("CC-BY-SA-4.0", "derived"), "pack.pdf": ("CC-BY-SA-4.0", "release")}
    files = []
    for root, dirs, names in os.walk(pack):
        dirs[:] = sorted(x for x in dirs if x != "__pycache__")
        for n in sorted(names):
            p = os.path.relpath(os.path.join(root, n), pack).replace(os.sep, "/")
            if p == "manifest.json":
                continue
            licence, role = (old[p]["licence"], old[p]["role"]) if p in old else new[p]
            data = open(os.path.join(root, n), "rb").read()
            files.append({"bytes": len(data), "licence": licence, "path": p, "role": role, "sha256": hashlib.sha256(data).hexdigest()})
    man["files"] = files
    write("manifest.json", json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    print("%s: released, %d files%s" % (own, len(files), "" if "pack.pdf" in {f["path"] for f in files} else "; print pack.html to pack.pdf and run this again"))


if __name__ == "__main__":
    main(sys.argv)
