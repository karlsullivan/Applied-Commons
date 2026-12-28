#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Deterministic checks for this pack revision.

    python3 tools/check.py [PACK_DIR] [--json]

Exit status 0 when every check passes, 1 otherwise.  The checks only read
the pack; the rebuild runs in a temporary copy.  A pass here means the files
are complete and consistent: it does not mean the design is adequate, which
is the independent reviewer's question, and it never stands in for a
physical test.

Set AC_PRIVATE_TERMS to a comma-separated list of words that must not appear
in any file (for example a private site location).
"""
import csv
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
IGNORED_DIRS = {"__pycache__", ".pytest_cache"}
ALLOWED_UNITS = {"m", "m2", "sheet", "pcs", "set"}


class Report:
    def __init__(self):
        self.results = []

    def add(self, name, ok, detail=""):
        self.results.append({"check": name, "pass": bool(ok), "detail": detail})

    @property
    def ok(self):
        return all(r["pass"] for r in self.results)

    def failed(self):
        return [r["check"] for r in self.results if not r["pass"]]


def sha256_file(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def read(pack, rel):
    with open(os.path.join(pack, rel), encoding="utf-8") as f:
        return f.read()


def rows(pack, rel):
    return list(csv.DictReader(io.StringIO(read(pack, rel))))


def all_files(pack):
    out = []
    for root, dirs, files in os.walk(pack):
        dirs[:] = sorted(d for d in dirs if d not in IGNORED_DIRS)
        for f in sorted(files):
            if f.endswith(".pyc"):
                continue
            out.append(os.path.relpath(os.path.join(root, f), pack).replace(os.sep, "/"))
    return out


def svg_meta(pack, rel):
    m = re.search(r'<metadata id="ac-pack">(.*?)</metadata>', read(pack, rel), re.S)
    import html
    return json.loads(html.unescape(m.group(1))) if m else {}


def check_manifest(pack, r):
    try:
        man = json.loads(read(pack, "manifest.json"))
    except Exception as e:  # noqa: BLE001
        r.add("manifest.parse", False, str(e))
        return None
    r.add("manifest.parse", True)
    listed = {f["path"]: f for f in man.get("files", [])}
    present = set(all_files(pack)) - {"manifest.json"}
    missing = sorted(set(listed) - present)
    unlisted = sorted(present - set(listed))
    r.add("manifest.files_present", not missing, "missing: %s" % ", ".join(missing) if missing else "")
    r.add("manifest.no_unlisted_files", not unlisted, "unlisted: %s" % ", ".join(unlisted) if unlisted else "")
    bad = [p for p, f in listed.items() if p in present and sha256_file(os.path.join(pack, p)) != f["sha256"]]
    r.add("manifest.hashes", not bad, "changed since the manifest was built: %s" % ", ".join(sorted(bad)) if bad else "")
    nolic = [p for p, f in listed.items() if not f.get("licence")]
    r.add("manifest.licences", not nolic, ", ".join(nolic))
    return man


def check_rebuild(pack, r):
    """Rebuild in a temporary copy: every derived file must come out identical."""
    tmp = tempfile.mkdtemp(prefix="acch-")
    try:
        dst = os.path.join(tmp, "pack")
        shutil.copytree(pack, dst, ignore=shutil.ignore_patterns(*IGNORED_DIRS, "*.pyc"))
        proc = subprocess.run([sys.executable, os.path.join(dst, "tools", "build.py"), dst],
                              capture_output=True, text=True)
        if proc.returncode != 0:
            r.add("rebuild.runs", False, (proc.stdout + proc.stderr).strip()[-400:])
            return
        r.add("rebuild.runs", True)
        sys.path.insert(0, os.path.join(dst, "tools"))
        try:
            import importlib
            build = importlib.import_module("build")
            derived = list(build.DERIVED) + ["manifest.json"]
        finally:
            sys.path.pop(0)
            sys.modules.pop("build", None)
        stale = []
        for rel in derived:
            a, b = os.path.join(pack, rel), os.path.join(dst, rel)
            if not os.path.exists(a) or sha256_file(a) != sha256_file(b):
                stale.append(rel)
        r.add("rebuild.derived_current", not stale,
              "differs from a fresh build (edited by hand or not rebuilt): %s" % ", ".join(stale) if stale else "")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def num(s):
    return float(s)


def check_bom(pack, r):
    b = rows(pack, "materials/bom.csv")
    errs = []
    known = 0.0
    unknown = []
    for row in b:
        up, lt = row["unit_price_eur"], row["line_total_eur"]
        if row["unit_required"] not in ALLOWED_UNITS:
            errs.append("line %s: unit %r" % (row["line"], row["unit_required"]))
        if up == "unknown" or lt == "unknown":
            if not (up == "unknown" and lt == "unknown"):
                errs.append("line %s: a missing price must show as unknown in both price columns" % row["line"])
            unknown.append(row["item"])
            continue
        try:
            calc = round(num(up) * num(row["purchase_qty"]), 2)
        except ValueError:
            errs.append("line %s: price or quantity not a number" % row["line"])
            continue
        if abs(calc - num(lt)) > 0.005:
            errs.append("line %s: %s x %s is %.2f, not %s" % (row["line"], up, row["purchase_qty"], calc, lt))
        known += num(lt)
    prices = {p["item"]: p for p in rows(pack, "materials/prices.csv")}
    for row in b:
        src = prices.get(row["item"])
        if src is None:
            errs.append("line %s: item %s has no row in prices.csv" % (row["line"], row["item"]))
        elif not src["unit_price_eur"].strip() and row["unit_price_eur"] != "unknown":
            errs.append("line %s: prices.csv has no price for %s but the BOM shows one" % (row["line"], row["item"]))
        elif src["unit_price_eur"].strip() and (not src["price_date"] or not src["source"]):
            errs.append("prices.csv: %s has a price without a date or source" % row["item"])
    r.add("bom.arithmetic_and_unknowns", not errs, "; ".join(errs))
    readme = read(pack, "README.md")
    if unknown:
        ok = "Total unknown" in readme and ("%.2f EUR" % known) in readme
        r.add("bom.total_honest", ok, "README must say the total is unknown and give %.2f EUR for the priced lines" % known)
    else:
        r.add("bom.total_honest", ("Total %.2f EUR" % known) in readme, "README total must be %.2f EUR" % known)
    return b


def check_consistency(pack, r, bom_rows):
    params = json.loads(read(pack, "design/parameters.json"))["controlled"]
    man = json.loads(read(pack, "manifest.json"))
    var = man.get("variant", {})
    cut = {c["part"]: c for c in rows(pack, "materials/cut-list.csv")}
    ga = svg_meta(pack, "design/drawings/CH-001-general-arrangement.svg").get("dims", {})
    parts = svg_meta(pack, "design/drawings/CH-002-parts.svg").get("dims", {})
    joints = svg_meta(pack, "design/drawings/CH-005-joints-anchoring.svg").get("dims", {})
    res = json.loads(read(pack, "engineering/calculations/results.json"))
    errs = []
    for k, pk in (("width", "width"), ("low_eave", "low_eave"), ("high_eave", "high_eave"), ("flock_hens", "flock_hens")):
        if num(ga.get(k, "nan")) != params[pk]:
            errs.append("CH-001 %s %s, parameters %s" % (k, ga.get(k), params[pk]))
    if num(ga.get("length", "nan")) != var.get("house_length"):
        errs.append("CH-001 length %s, manifest %s" % (ga.get("length"), var.get("house_length")))
    if num(ga.get("height", "nan")) != var.get("height"):
        errs.append("CH-001 height %s, manifest %s" % (ga.get("height"), var.get("height")))
    for pid, c in cut.items():
        for dim, col in (("length", "length_mm"), ("width", "width_mm")):
            key = "%s.%s" % (pid, dim)
            if key in parts and parts[key] != c[col]:
                errs.append("CH-002 %s %s, cut list %s" % (key, parts[key], c[col]))
        if "%s.length" % pid not in parts:
            errs.append("CH-002 has no dimensioned length for %s" % pid)
    nests = sum(int(c["qty"]) for p, c in cut.items() if p == "P40") * 2
    if str(nests) != ga.get("n_nests"):
        errs.append("CH-001 %s nests, cut list %d (2 per P40 floor)" % (ga.get("n_nests"), nests))
    if ga.get("n_perches") != cut["P37"]["qty"]:
        errs.append("CH-001 %s perches, cut list %s" % (ga.get("n_perches"), cut["P37"]["qty"]))
    r.add("drawings.match_cut_list", not errs, "; ".join(errs))
    # fasteners: drawing counts against the BOM
    errs = []
    by_item = {b["item"]: b for b in bom_rows}
    for item in ("S5x45", "H5x45", "S5x70", "S6x100", "S6x160", "CS5x40", "B10x200", "B12x130"):
        need = joints.get("screw_count." + item)
        b = by_item.get(item)
        if b is None or need is None or b["qty_required"] != need:
            errs.append("%s: CH-005 %s, BOM %s" % (item, need, b and b["qty_required"]))
            continue
        m = re.match(r"box of (\d+)$", b["purchase_unit"])
        if m and int(b["purchase_qty"]) * int(m.group(1)) < int(need):
            errs.append("%s: %s boxes of %s do not cover %s" % (item, b["purchase_qty"], m.group(1), need))
        if not m and int(b["purchase_qty"]) < int(need):
            errs.append("%s: %s bought, %s needed" % (item, b["purchase_qty"], need))
    r.add("bom.fasteners_match_drawings", not errs, "; ".join(errs))
    # timber and stock
    errs = []
    pieces, timber_mm = {}, {}
    timber_kinds = sorted({c["material"] for c in cut.values() if c["stock_mm"]})
    for s in rows(pack, "materials/stock-plan.csv"):
        if s["stock"] not in timber_kinds:
            continue
        for cutp in s["cuts"].split(" + "):
            pid, ln = cutp.split(" ")
            pieces[pid] = pieces.get(pid, 0) + 1
            timber_mm[s["stock"]] = timber_mm.get(s["stock"], 0.0) + num(ln)
            if ln != cut[pid]["stock_mm"]:
                errs.append("stock plan cuts %s at %s, cut list stock length %s" % (pid, ln, cut[pid]["stock_mm"]))
            if num(cut[pid]["stock_mm"]) < num(cut[pid]["length_mm"]):
                errs.append("%s: stock length shorter than the part" % pid)
        if num(s["used_mm"]) + num(s["offcut_mm"]) > num(s["stock_length_mm"]):
            errs.append("%s board %s over-used" % (s["stock"], s["board"]))
    for pid, c in cut.items():
        if c["material"] in timber_kinds and pieces.get(pid, 0) != int(c["qty"]):
            errs.append("%s: cut list %s, stock plan %s" % (pid, c["qty"], pieces.get(pid, 0)))
    for kind in timber_kinds:
        t = by_item.get(kind)
        if t is None or abs(num(t["qty_required"]) - round(timber_mm.get(kind, 0) / 1000.0, 2)) > 0.011:
            errs.append("BOM %s %s m, stock plan %.2f m" % (kind, t and t["qty_required"], timber_mm.get(kind, 0) / 1000.0))
    ply = [s for s in rows(pack, "materials/stock-plan.csv") if s["stock"] == "PLY18"]
    n_ply = sum(len(s["cuts"].split(" + ")) for s in ply)
    need_ply = sum(int(c["qty"]) for c in cut.values() if c["material"] == "PLY18")
    if n_ply != need_ply:
        errs.append("plywood: stock plan %d pieces, cut list %d" % (n_ply, need_ply))
    if by_item.get("PLY18") is None or int(float(by_item["PLY18"]["purchase_qty"])) != len(ply):
        errs.append("BOM plywood sheets differ from the stock plan (%d)" % len(ply))
    r.add("stock_plan.covers_cut_list", not errs, "; ".join(errs))
    # instructions name every part with its size
    ins = read(pack, "construction/instructions.md")
    errs = []
    for pid, c in cut.items():
        if pid not in ins:
            errs.append("%s not mentioned" % pid)
        if c["length_mm"] not in ins:
            errs.append("%s length %s not in the instructions" % (pid, c["length_mm"]))
    for m in re.finditer(r"\[figure (step-\d+)\]", ins):
        if not os.path.exists(os.path.join(pack, "construction", "figures", m.group(1) + ".svg")):
            errs.append("missing figure %s" % m.group(1))
    for m in set(re.findall(r"\bCH-00\d\b", ins)):
        if not any(f.startswith("design/drawings/" + m) for f in all_files(pack)):
            errs.append("instructions cite %s, which does not exist" % m)
    r.add("instructions.match_parts_and_drawings", not errs, "; ".join(errs))
    # CAD
    errs = []
    xs, ys, zs = [], [], []
    for m in re.finditer(r"vertex (\S+) (\S+) (\S+)", read(pack, "design/cad/chicken-house.stl")):
        xs.append(num(m.group(1)))
        ys.append(num(m.group(2)))
        zs.append(num(m.group(3)))
    ext = (max(xs) - min(xs), max(ys) - min(ys), max(zs)) if xs else (0, 0, 0)
    for k, e in zip(("length", "width", "height"), ext):
        if abs(e - var.get(k, -1)) > 1.0:
            errs.append("STL %s %.1f, manifest variant %s" % (k, e, var.get(k)))
    scad = read(pack, "design/cad/chicken-house.scad")
    for var_, val in (("W", params["width"]), ("le", params["low_eave"]), ("he", params["high_eave"]),
                      ("hens", params["flock_hens"]), ("L", var.get("house_length"))):
        if not re.search(r"\b%s = %s;" % (var_, re.escape(cut_fmt(val))), scad):
            errs.append("chicken-house.scad %s differs from the parameters" % var_)
    r.add("cad.matches_parameters", not errs, "; ".join(errs))
    # fastener set-out to EN 1995-1-1 Table 8.2 / 8.4: every row passes and is shown in results.md
    errs = []
    md = read(pack, "engineering/calculations/results.md")
    if not res.get("setouts"):
        errs.append("results.json has no fastener set-out")
    for so in res.get("setouts", []):
        if not so["ok"] or so["provided"] < so["required"] - 1e-6:
            errs.append("%s %s %s: %s < %s" % (so["joint"], so["member"], so["rule"], so["provided"], so["required"]))
        if so["joint"] not in md:
            errs.append("%s not shown in results.md" % so["joint"])
    r.add("calc.fastener_setout", not errs, "; ".join(errs[:6]))


def cut_fmt(v):
    return str(int(v)) if float(v).is_integer() else "%.1f" % v


def check_calculations(pack, r, bom_rows):
    res = json.loads(read(pack, "engineering/calculations/results.json"))
    fails = [c["id"] for c in res["checks"] if not c["pass"] and not c["id"].startswith("STAB")]
    r.add("calc.strength_and_stiffness", not fails, "failing: %s" % ", ".join(fails) if fails else "")
    stab = [c["id"] for c in res["checks"] if not c["pass"] and c["id"].startswith("STAB")]
    r.add("calc.stability", not stab, "failing: %s" % ", ".join(stab) if stab else "")
    bad = [x["rule"] for x in res.get("rules", []) if not x["pass"]]
    r.add("calc.welfare_rules", bool(res.get("rules")) and not bad, "failing: %s" % ", ".join(bad) if bad else "")
    guide = read(pack, "operation/operating-guide.md")
    plate = read(pack, "design/drawings/nameplate.svg")
    t = "%.1f kN" % res["stability"]["anchor_tension_kN"]
    r.add("calc.anchor_force_stated", t in guide and t in plate,
          "the operating guide and the nameplate must state the anchor proof load %s" % t)


def latest_recommendation(review):
    """What the last review recorded under "## Reviews" recommends, in lower case ("" when
    none says): a build-ready claim needs approve (independent audit 2026-12-28)."""
    m = re.search(r"^## Reviews[ \t]*$", review, re.M)
    recs = re.findall(r"^\|\s*Recommendation[^|\n]*\|\s*([^|\n]*?)\s*\|", review[m.end():], re.M) if m else []
    return recs[-1].lower() if recs else ""


def check_status(pack, r, man):
    st = (man or {}).get("status", {})
    review = read(pack, "engineering/review.md")
    reviewed = bool(re.search(r"^## Reviews\s+(?!None yet)\S", review, re.M))
    latest = latest_recommendation(review)
    errs = []
    if st.get("build_ready") or st.get("release") in ("build-ready", "released"):
        if not reviewed:
            errs.append("build-ready claimed without an independent review record")
        elif not latest.startswith("approve"):
            errs.append("build-ready claimed but the latest review recommends %s" % (latest or "nothing"))
        if st.get("blockers"):
            errs.append("build-ready claimed with open blockers")
    granted = (st.get("package_maturity") or {}).get("granted")
    if granted is not None and not reviewed:
        errs.append("maturity granted without a review record")
    elif granted is not None and not latest.startswith("approve"):
        errs.append("maturity granted but the latest review recommends %s" % (latest or "nothing"))
    if granted is not None and granted >= 5 and not has_evidence(pack):
        errs.append("physical maturity claimed without evidence files")
    tr = rows(pack, "commissioning/test-record.csv")
    claimed = [t["test"] for t in tr if t["result"].strip().lower() in ("pass", "passed")]
    if claimed and not has_evidence(pack):
        errs.append("test record claims passes (%s) with no evidence files" % ", ".join(claimed))
    r.add("status.no_unearned_claims", not errs, "; ".join(errs))


def has_evidence(pack):
    return any(f.startswith("evidence/") and f != "evidence/README.md" for f in all_files(pack))


def check_offline(pack, r):
    page = read(pack, "pack.html")
    bad = re.findall(r'(?:src|srcset)\s*=\s*"(?:https?:)?//[^"]*"|<link[^>]+href="(?:https?:)?//[^"]*"|@import|url\(\s*["\']?(?:https?:)?//', page)
    r.add("offline.no_external_loads", not bad, "external loads: %s" % bad[:3] if bad else "")
    missing = [s for s in ("Bill of materials", "Cut list", "Assembly", "Commissioning", "CH-001", "Roll-away", "NOT BUILD-READY") if s not in page]
    r.add("offline.complete", not missing, "pack.html lacks: %s" % ", ".join(missing) if missing else "")


def check_docs_standard(pack, r, man):
    """ac-build-pack-docs: a closed STEP solid per part, an OKH manifest, a nameplate."""
    errs = []
    text = read(pack, "design/cad/chicken-house.step")
    ents = dict(re.findall(r"^#(\d+)=(.*);$", text, re.M))
    breps = [k for k, v in ents.items() if v.startswith("MANIFOLD_SOLID_BREP(")]
    for k in breps:
        shell = ents[re.search(r",#(\d+)\)$", ents[k]).group(1)]
        faces = re.findall(r"#(\d+)", shell)
        uses, verts = {}, set()
        for fk in faces:
            bound = ents[re.match(r"ADVANCED_FACE\('',\(#(\d+)\)", ents[fk]).group(1)]
            loop = ents[re.search(r"#(\d+)", bound).group(1)]
            for oe in re.findall(r"#(\d+)", loop):
                ek, sense = re.match(r"ORIENTED_EDGE\('',\*,\*,#(\d+),\.(T|F)\.\)", ents[oe]).groups()
                uses.setdefault(ek, []).append(sense)
                verts.update(re.findall(r"#(\d+)", ents[ek])[:2])
        open_edges = [e for e, s in uses.items() if sorted(s) != ["F", "T"]]
        if open_edges or len(verts) - len(uses) + len(faces) != 2:
            errs.append("STEP solid #%s is not closed" % k)
    n_scad = len(re.findall(r"^color\(", read(pack, "design/cad/chicken-house.scad"), re.M))
    if not breps or len(breps) != n_scad:
        errs.append("chicken-house.step has %d solids, chicken-house.scad %d" % (len(breps), n_scad))
    okh = read(pack, "okh.yml")
    for key in ("okhv:", "license:", "bom:", "manufacturing-instructions:", "documentation-home:"):
        if key not in okh:
            errs.append("okh.yml lacks %s" % key)
    plate = read(pack, "design/drawings/nameplate.svg")
    for s in (man.get("id", ""), "revision %s" % man.get("revision", ""), "CERN-OHL-S-2.0", "Rated: ", "<path"):
        if s not in plate:
            errs.append("nameplate lacks %r" % s)
    if "ac-build-pack-docs" not in (man.get("standards") or []):
        errs.append("manifest does not list ac-build-pack-docs")
    r.add("docs_standard.step_okh_nameplate", not errs, "; ".join(errs))


def check_private(pack, r):
    terms = [t.strip().lower() for t in os.environ.get("AC_PRIVATE_TERMS", "").split(",") if t.strip()]
    hits = []
    for rel in all_files(pack):
        if rel.endswith((".stl", ".dxf")):
            continue
        txt = read(pack, rel).lower()
        hits += ["%s in %s" % (t, rel) for t in terms if re.search(r"(?<!\w)%s(?!\w)" % re.escape(t), txt)]
    r.add("privacy.no_private_terms", not hits, "; ".join(hits[:5]))


def run(pack):
    r = Report()
    man = check_manifest(pack, r)
    check_rebuild(pack, r)
    try:
        bom_rows = check_bom(pack, r)
        check_consistency(pack, r, bom_rows)
        check_calculations(pack, r, bom_rows)
    except (OSError, KeyError, ValueError) as e:
        r.add("files.readable", False, "%s: %s" % (type(e).__name__, e))
    else:
        r.add("files.readable", True)
    try:
        check_status(pack, r, man)
        check_offline(pack, r)
        check_docs_standard(pack, r, man)
        check_private(pack, r)
    except (OSError, KeyError, ValueError) as e:
        r.add("files.readable_status", False, "%s: %s" % (type(e).__name__, e))
    return r


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    pack = os.path.abspath(args[0]) if args else os.path.abspath(os.path.join(HERE, ".."))
    r = run(pack)
    if "--json" in sys.argv:
        print(json.dumps({"pass": r.ok, "results": r.results}, indent=2))
    else:
        for x in r.results:
            print("%-4s %-40s %s" % ("ok" if x["pass"] else "FAIL", x["check"], "" if x["pass"] else x["detail"]))
        print("\n%s: %d of %d checks pass" % ("PASS" if r.ok else "FAIL",
                                               sum(x["pass"] for x in r.results), len(r.results)))
    sys.exit(0 if r.ok else 1)


if __name__ == "__main__":
    main()
