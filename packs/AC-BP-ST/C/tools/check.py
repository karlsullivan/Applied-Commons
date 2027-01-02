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
ALLOWED_UNITS = {"m", "sheet", "pcs", "bottle", "set"}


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



def plain(node):
    """design/parameters.json values without their units and sources (ac-engineering-data/1)."""
    if not isinstance(node, dict):
        return node
    if "value" in node:
        return node["value"]
    d = {k: plain(v) for k, v in node.items()}
    return [d["min"], d["max"]] if set(d) == {"min", "max"} else d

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
    # vendored third-party files: own licence (not the pack's), a recorded upstream, and the upstream LICENSE kept
    vend = {p: f for p, f in listed.items() if f.get("role") == "vendored"}
    errs = [p for p, f in vend.items() if f.get("licence") in ("CERN-OHL-S-2.0", "CC-BY-SA-4.0", "GPL-3.0-or-later")
            or "@" not in f.get("upstream", "")]
    lic = [p for p in vend if p.endswith("/LICENSE")]
    if vend and not lic:
        errs.append("no upstream LICENSE among the vendored files")
    errs += ["%s is not the MIT notice" % p for p in lic if p in present and "MIT License" not in read(pack, p)]
    r.add("manifest.vendored", not errs, "; ".join(errs))
    return man


def check_rebuild(pack, r):
    """Rebuild in a temporary copy: every derived file must come out identical."""
    tmp = tempfile.mkdtemp(prefix="acst-")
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
    params = plain(json.loads(read(pack, "design/parameters.json")))["controlled"]
    cut = {c["part"]: c for c in rows(pack, "materials/cut-list.csv")}
    ga = svg_meta(pack, "design/drawings/ST-001-general-arrangement.svg").get("dims", {})
    parts = svg_meta(pack, "design/drawings/ST-002-parts.svg").get("dims", {})
    joints = svg_meta(pack, "design/drawings/ST-003-joints.svg").get("dims", {})
    wall = svg_meta(pack, "design/drawings/ST-005-cleat-wall-and-gridfinity-shelf.svg").get("dims", {})
    parts = dict(parts, **{k: v for k, v in wall.items() if re.match(r"P\d\d\.", k)})
    joints = dict(joints, **{k: v for k, v in wall.items() if k.startswith("screw_count.")})
    errs = []
    for k in ("length", "height", "timber_level_2", "shelf_level_1", "shelf_level_2", "slot_width"):
        if num(ga.get(k, "nan")) != params[k]:
            errs.append("ST-001 %s %s, parameters %s" % (k, ga.get(k), params[k]))
    for pid in ("P04", "P05", "P06"):
        if ga.get("length") != cut[pid]["length_mm"]:
            errs.append("ST-001 length %s, cut list %s %s" % (ga.get("length"), pid, cut[pid]["length_mm"]))
    if num(ga.get("overall_height", "nan")) != params["height"] + params["timber_thickness"]:
        errs.append("ST-001 overall height %s, parameters %s + slat" % (ga.get("overall_height"), params["height"]))
    if ga.get("height") != cut["P01"]["length_mm"]:
        errs.append("ST-001 height %s, cut list P01 %s" % (ga.get("height"), cut["P01"]["length_mm"]))
    if ga.get("depth") != cut["P02"]["length_mm"] and num(ga.get("depth", "nan")) != num(cut["P02"]["length_mm"]) + params["timber_thickness"]:
        errs.append("ST-001 depth %s, long rung P02 %s + rail" % (ga.get("depth"), cut["P02"]["length_mm"]))
    for pid, c in cut.items():
        for dim, col in (("length", "length_mm"), ("width", "width_mm")):
            key = "%s.%s" % (pid, dim)
            if key in parts and parts[key] != c[col]:
                errs.append("ST-002/ST-005 %s %s, cut list %s" % (key, parts[key], c[col]))
        if "%s.length" % pid not in parts:
            errs.append("ST-002 or ST-005 has no dimensioned length for %s" % pid)
    r.add("drawings.match_cut_list", not errs, "; ".join(errs))
    # fasteners: drawing counts against the BOM
    errs = []
    by_item = {b["item"]: b for b in bom_rows}
    for item in ("S5x45", "S5x70", "S5x90", "S4x40", "S4x30"):
        need = joints.get("screw_count." + item)
        b = by_item.get(item)
        if b is None or need is None or b["qty_required"] != need:
            errs.append("%s: drawings %s, BOM %s" % (item, need, b and b["qty_required"]))
            continue
        m = re.match(r"box of (\d+)$", b["purchase_unit"])
        if m and int(b["purchase_qty"]) * int(m.group(1)) < int(need):
            errs.append("%s: %s boxes of %s do not cover %s" % (item, b["purchase_qty"], m.group(1), need))
    r.add("bom.fasteners_match_drawings", not errs, "; ".join(errs))
    # timber and stock
    errs = []
    pieces = {}
    timber_mm = 0.0
    for s in rows(pack, "materials/stock-plan.csv"):
        if s["stock"] != "T45x95":
            continue
        for cutp in s["cuts"].split(" + "):
            pid, ln = cutp.split(" ")
            pieces[pid] = pieces.get(pid, 0) + 1
            timber_mm += num(ln)
            if ln != cut[pid]["stock_mm"]:
                errs.append("stock plan cuts %s at %s, cut list stock length %s" % (pid, ln, cut[pid]["stock_mm"]))
            if num(cut[pid]["stock_mm"]) < num(cut[pid]["length_mm"]):
                errs.append("%s: stock length shorter than the part" % pid)
        if num(s["used_mm"]) + num(s["offcut_mm"]) > num(s["stock_length_mm"]):
            errs.append("board %s over-used" % s["board"])
    for pid, c in cut.items():
        if c["material"] == "T45x95" and pieces.get(pid, 0) != int(c["qty"]):
            errs.append("%s: cut list %s, stock plan %s" % (pid, c["qty"], pieces.get(pid, 0)))
    t = by_item.get("T45x95")
    if t and abs(num(t["qty_required"]) - round(timber_mm / 1000.0, 2)) > 0.011:
        errs.append("BOM timber %s m, stock plan %.2f m" % (t["qty_required"], timber_mm / 1000.0))
    r.add("stock_plan.covers_cut_list", not errs, "; ".join(errs))
    # instructions name every part with its size
    ins = read(pack, "construction/instructions.md")
    errs = []
    for pid, c in cut.items():
        if pid not in ins:
            errs.append("%s not mentioned" % pid)
        if c["length_mm"] not in ins:
            errs.append("%s length %s not in the instructions" % (pid, c["length_mm"]))
    # ac-assembly/2: one drawing for every step
    steps = ins.split("\n## Steps\n", 1)[-1].split("\n## ", 1)[0]
    for n in range(1, len(re.findall(r"(?m)^\d+\. \*\*", steps)) + 1):
        if not os.path.exists(os.path.join(pack, "construction", "figures", "step-%d.svg" % n)):
            errs.append("missing figure step-%d" % n)
    for m in set(re.findall(r"\bST-00\d\b", ins)):
        if not any(f.startswith("design/drawings/" + m) for f in all_files(pack)):
            errs.append("instructions cite %s, which does not exist" % m)
    r.add("instructions.match_parts_and_drawings", not errs, "; ".join(errs))
    # CAD
    errs = []
    xs, ys, zs = [], [], []
    for m in re.finditer(r"vertex (\S+) (\S+) (\S+)", read(pack, "design/cad/storage-rack.stl")):
        xs.append(num(m.group(1)))
        ys.append(num(m.group(2)))
        zs.append(num(m.group(3)))
    ext = (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)) if xs else (0, 0, 0)
    top = params["height"] + params["timber_thickness"]
    if abs(ext[0] - params["length"]) > 0.15 or abs(ext[2] - top) > 0.15 \
            or abs(ext[1] - num(ga.get("depth", "nan"))) > 1.0:
        errs.append("STL extents %s, parameters %s long, %s high, %s deep" % (ext, params["length"], top, ga.get("depth")))
    scad = read(pack, "design/cad/storage-rack.scad")
    for k, var in (("length", "L"), ("height", "H"), ("bays", "bays")):
        if not re.search(r"\b%s = %s;" % (var, re.escape(cut_fmt(params[k]))), scad):
            errs.append("storage-rack.scad %s differs from the parameters" % var)
    r.add("cad.matches_parameters", not errs, "; ".join(errs))


def cut_fmt(v):
    return str(int(v)) if float(v).is_integer() else "%.1f" % v


def check_calculations(pack, r, bom_rows):
    res = json.loads(read(pack, "engineering/calculations/results.json"))
    fails = [c["id"] for c in res["checks"] if not c["pass"] and not c["id"].startswith("TIP")]
    r.add("calc.strength_and_stiffness", not fails, "failing: %s" % ", ".join(fails) if fails else "")
    tip = [c["id"] for c in res["checks"] if not c["pass"] and c["id"].startswith("TIP")]
    r.add("calc.stability", not tip, "failing: %s" % ", ".join(tip) if tip else "")
    guide = read(pack, "operation/operating-guide.md")
    st = res["stability"]
    limits = ["%.0f N forward" % st["front"]["operating_limit_N"], "%.0f N along" % st["along"]["operating_limit_N"]]
    r.add("calc.push_limits_stated", all(x in guide for x in limits),
          "the operating guide must state the push limits: %s" % ", ".join(limits))

    # the anchors stop the rack tipping: the pack must say so everywhere it matters
    man = json.loads(read(pack, "manifest.json"))
    plate = read(pack, "design/drawings/nameplate.svg")
    ok = (any(b["item"] == "S5x90" and "wall studs" in b.get("parts", "") for b in bom_rows) and "**Anchor it.**" in guide
          and "Anchored to the wall" in plate and any("anchor" in c for c in man.get("safety_constraints", [])))
    r.add("calc.anchor_required_stated", ok,
          "BOM line S5x90 into the wall studs, 'Anchor it.' in the operating guide, the nameplate and the manifest safety constraints must all require the anchors")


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


def check_build_pack_docs(pack, r):
    """Standard ac-build-pack-docs: Open Know-How manifest, nameplate, standards listed."""
    man = json.loads(read(pack, "manifest.json"))
    params = plain(json.loads(read(pack, "design/parameters.json")))
    errs = []
    okh = read(pack, "okh.yml")
    fields = dict(re.findall(r"^([a-z-]+):\s*(.*)$", okh, re.M))
    for k in ("okhv", "name", "version", "license", "licensor", "documentation-language", "function", "bom",
              "manufacturing-instructions", "user-manual", "standard-compliance"):
        if k not in fields:
            errs.append("okh.yml lacks %s" % k)
    if fields.get("version", "").strip('"') != man["revision"]:
        errs.append("okh.yml version %s, revision %s" % (fields.get("version"), man["revision"]))
    if "hardware: CERN-OHL-S-2.0" not in okh or "documentation: CC-BY-SA-4.0" not in okh:
        errs.append("okh.yml licences")
    for k in ("bom", "manufacturing-instructions", "user-manual"):
        if fields.get(k) and not os.path.exists(os.path.join(pack, fields[k])):
            errs.append("okh.yml %s points to a missing file" % k)
    for code in man.get("standards", []):
        if "- %s" % code not in okh:
            errs.append("okh.yml standard-compliance lacks %s" % code)
    if "ac-build-pack-docs" not in man.get("standards", []):
        errs.append("manifest standards lacks ac-build-pack-docs")
    plate = read(pack, "design/drawings/nameplate.svg")
    d = params["duty"]
    for s in ("%s revision %s" % (man["id"], man["revision"]), "CERN-OHL-S-2.0", "Maker:", "Build date:",
              "pack-%s.html" % man["id"].lower(), "%s kg" % d["shelf_load_kg_per_bay"],
              "%s kg" % d["timber_level_load_kg"], "%s kg" % d["sheet_load_kg"]):
        if s not in plate:
            errs.append("nameplate lacks %r" % s)
    if "nameplate" not in read(pack, "construction/instructions.md"):
        errs.append("the instructions do not fix the nameplate")
    r.add("docs.okh_and_nameplate", not errs, "; ".join(errs))


def has_evidence(pack):
    return any(f.startswith("evidence/") and f != "evidence/README.md" for f in all_files(pack))


def check_offline(pack, r):
    page = read(pack, "pack.html")
    bad = re.findall(r'(?:src|srcset)\s*=\s*"(?:https?:)?//[^"]*"|<link[^>]+href="(?:https?:)?//[^"]*"|@import|url\(\s*["\']?(?:https?:)?//', page)
    r.add("offline.no_external_loads", not bad, "external loads: %s" % bad[:3] if bad else "")
    missing = [s for s in ("Bill of materials", "Cut list", "Assembly", "Commissioning", "ST-001") if s not in page] + (
        [] if "RELEASED" in page or "DRAFT" in page else ["a release or draft banner"])
    r.add("offline.complete", not missing, "pack.html lacks: %s" % ", ".join(missing) if missing else "")


def check_private(pack, r):
    terms = [t.strip().lower() for t in os.environ.get("AC_PRIVATE_TERMS", "").split(",") if t.strip()]
    hits = []
    for rel in all_files(pack):
        if rel.endswith((".stl", ".dxf", ".pdf")):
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
        check_private(pack, r)
        check_build_pack_docs(pack, r)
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
