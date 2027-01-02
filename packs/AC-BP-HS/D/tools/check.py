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
import html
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
ALLOWED_UNITS = {"m", "pcs"}
STABILITY = ("TIP-SIDE", "TIP-BACK", "TIP-LEAN")
DWG = "design/drawings/"
OKH_FIELDS = ("okhv", "name", "version", "license", "licensor", "documentation-language", "function", "bom",
              "manufacturing-instructions", "user-manual", "standard-compliance")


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
    return json.loads(html.unescape(m.group(1))) if m else {}


def params_of(pack):
    """design/parameters.json without the units and sources."""
    def plain(d):
        return d["value"] if "value" in d else {k: plain(v) for k, v in d.items()}
    return plain(json.loads(read(pack, "design/parameters.json")))


def num(s):
    return float(s)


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
    errs = []
    if "ac-build-pack-docs" not in man.get("standards", []):
        errs.append("standards lacks ac-build-pack-docs")
    if not isinstance(man.get("library_items"), list) or not man.get("library_items_note"):
        errs.append("library_items (list) and library_items_note are required")
    for k in ("length", "width", "height"):
        if k not in man.get("variant", {}):
            errs.append("variant lacks %s" % k)
    if "okh.yml" not in listed:
        errs.append("okh.yml not listed")
    r.add("manifest.standards_library_variant", not errs, "; ".join(errs))
    return man


def check_rebuild(pack, r):
    """Rebuild in a temporary copy: every derived file must come out identical."""
    tmp = tempfile.mkdtemp(prefix="achs-")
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


def check_bom(pack, r):
    b = rows(pack, "materials/bom.csv")
    errs = []
    known = 0.0
    unknown = []
    for row in b:
        up, lt = row["unit_price_eur"], row["line_total_eur"]
        if row["unit_required"] not in ALLOWED_UNITS:
            errs.append("line %s: unit %r" % (row["line"], row["unit_required"]))
        if not up or not lt:
            if up or lt:
                errs.append("line %s: a missing price must be blank in both price columns" % row["line"])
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
        elif not src["unit_price_eur"].strip() and row["unit_price_eur"]:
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


def stl_extents(pack):
    xs, ys, zs = [], [], []
    for m in re.finditer(r"vertex (\S+) (\S+) (\S+)", read(pack, "design/cad/shaving-horse.stl")):
        xs.append(num(m.group(1)))
        ys.append(num(m.group(2)))
        zs.append(num(m.group(3)))
    return (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)) if xs else (0, 0, 0)


def check_consistency(pack, r, bom_rows, man):
    params = params_of(pack)["controlled"]
    cut = {c["part"]: c for c in rows(pack, "materials/cut-list.csv")}
    ga = svg_meta(pack, DWG + "HS-001-general-arrangement.svg").get("dims", {})
    parts = svg_meta(pack, DWG + "HS-002-parts.svg").get("dims", {})
    det = svg_meta(pack, DWG + "HS-003-joints-and-clamp.svg").get("dims", {})
    variant = (man or {}).get("variant", {})
    errs = []
    if num(ga.get("seat_height", "nan")) != params["seat_height"]:
        errs.append("HS-001 seat_height %s, parameters %s" % (ga.get("seat_height"), params["seat_height"]))
    for k, v in (("overall_length", "length"), ("overall_width", "width"), ("overall_height", "height")):
        if ga.get(k) is None or abs(num(ga[k]) - num(variant.get(v, "nan"))) > 1.0:
            errs.append("HS-001 %s %s, manifest variant %s %s" % (k, ga.get(k), v, variant.get(v)))
    if det.get("pivot_height") != ga.get("pivot_height"):
        errs.append("HS-003 pivot height differs from HS-001")
    for pid, c in cut.items():
        for dim, col in (("length", "length_mm"), ("width", "width_mm")):
            if parts.get("%s.%s" % (pid, dim)) != c[col]:
                errs.append("HS-002 %s %s %s, cut list %s" % (pid, dim, parts.get("%s.%s" % (pid, dim)), c[col]))
    if num(cut["P01"]["length_mm"]) != params["beam_length"]:
        errs.append("P01 must be the beam length")
    if num(parts.get("P08.lower_hole", "nan")) != params["bar_radius_lower"]:
        errs.append("HS-002 lower crossbar hole differs from the parameters")
    if num(parts.get("P08.upper_hole", "nan")) != params["bar_radius_upper"] - params["bar_radius_lower"]:
        errs.append("HS-002 upper crossbar hole differs from the parameters")
    r.add("drawings.match_cut_list", not errs, "; ".join(errs))
    errs = []
    by_item = {b["item"]: b for b in bom_rows}
    if str(by_item.get("S6x80", {}).get("qty_required")) != det.get("screw_count.S6x80"):
        errs.append("S6x80: HS-003 %s, BOM %s" % (det.get("screw_count.S6x80"), by_item.get("S6x80", {}).get("qty_required")))
    for b in bom_rows:
        m = re.match(r"box of (\d+)$", b["purchase_unit"])
        have = num(b["purchase_qty"]) * (int(m.group(1)) if m else 1)
        if have < num(b["qty_required"]):
            errs.append("%s: %s bought, %s needed" % (b["item"], have, b["qty_required"]))
    r.add("bom.fasteners_match_drawings", not errs, "; ".join(errs))
    errs = []
    pieces, total = {}, 0.0
    for s in rows(pack, "materials/stock-plan.csv"):
        for cutp in s["cuts"].split(" + "):
            pid, ln = cutp.split(" ")
            pieces[pid] = pieces.get(pid, 0) + 1
            total += num(ln)
            if ln != cut[pid]["stock_mm"]:
                errs.append("stock plan cuts %s at %s, cut list stock length %s" % (pid, ln, cut[pid]["stock_mm"]))
            if num(cut[pid]["stock_mm"]) < num(cut[pid]["length_mm"]):
                errs.append("%s: stock length shorter than the part" % pid)
        if num(s["used_mm"]) + num(s["end_trim_mm"]) + num(s["offcut_mm"]) > num(s["stock_length_mm"]):
            errs.append("board %s over-used" % s["board"])
    for pid, c in cut.items():
        need = -(-int(c["qty"]) // int(c["per_stock_piece"]))
        if pieces.get(pid, 0) != need:
            errs.append("%s: %s parts need %d stock pieces, stock plan %s" % (pid, c["qty"], need, pieces.get(pid, 0)))
    if abs(num(by_item["T45x95"]["qty_required"]) - total / 1000.0) > 0.011:
        errs.append("BOM T45x95 %s m, stock plan %.2f m" % (by_item["T45x95"]["qty_required"], total / 1000.0))
    r.add("stock_plan.covers_cut_list", not errs, "; ".join(errs))
    ins = read(pack, "construction/instructions.md")
    steps = ins.split("\n5. **")[-1]              # from the first step that fits parts together
    errs = []
    for pid, c in cut.items():
        if pid not in ins:
            errs.append("%s not mentioned" % pid)
        if c["length_mm"] not in ins:
            errs.append("%s length %s not in the instructions" % (pid, c["length_mm"]))
        if pid not in steps:
            errs.append("%s is cut but never fitted" % pid)
    # ac-assembly/2: one drawing for every step
    for n in re.findall(r"(?m)^(\d+)\. \*\*", ins.split("## Steps", 1)[-1]):
        if not os.path.exists(os.path.join(pack, "construction", "figures", "step-%s.svg" % n)):
            errs.append("missing figure step-%s" % n)
    for m in set(re.findall(r"\bHS-00\d\b", ins)):
        if not any(f.startswith(DWG + m) for f in all_files(pack)):
            errs.append("instructions cite %s, which does not exist" % m)
    if "nameplate" not in ins.lower():
        errs.append("no step fixes the nameplate")
    r.add("instructions.match_parts_and_drawings", not errs, "; ".join(errs))
    errs = []
    for got, k in zip(stl_extents(pack), ("length", "width", "height")):
        if abs(got - num(variant.get(k, "nan"))) > 1.0:
            errs.append("STL %s %.1f, manifest variant %s" % (k, got, variant.get(k)))
    scad = read(pack, "design/cad/shaving-horse.scad")
    for k, var in (("seat_height", "seat"), ("beam_length", "L")):
        if not re.search(r"\b%s = %s;" % (var, re.escape(cut_fmt(params[k]))), scad):
            errs.append("shaving-horse.scad %s differs from the parameters" % var)
    r.add("cad.matches_parameters", not errs, "; ".join(errs))


def cut_fmt(v):
    return str(int(v)) if float(v).is_integer() else "%.1f" % v


def check_calculations(pack, r):
    res = json.loads(read(pack, "engineering/calculations/results.json"))
    fails = [c["id"] for c in res["checks"] if not c["pass"] and c["id"] not in STABILITY]
    r.add("calc.strength_and_stiffness", not fails, "failing: %s" % ", ".join(fails) if fails else "")
    st = [c["id"] for c in res["checks"] if not c["pass"] and c["id"] in STABILITY]
    missing = [s for s in STABILITY if s not in {c["id"] for c in res["checks"]}]
    r.add("calc.stability", not st and not missing, "failing: %s; missing: %s" % (st, missing))
    ids = {c["id"] for c in res["checks"]}
    lost = [k for k in ("HOLD-LOWER", "HOLD-UPPER", "OPEN-LOWER", "OPEN-UPPER", "REACH", "PIVOT-WOOD", "PIVOT-ROD", "BAR-BEND", "POST-JOINT", "LEG-JOINT", "RACK") if k not in ids]
    if sum(k.startswith("SETOUT-") for k in ids) < 8:
        lost.append("set-out checks")
    r.add("calc.clamp_checks_present", not lost, "missing: %s" % ", ".join(lost))
    narrow = {c["id"] for c in res["checks"] if c["utilisation"] >= res.get("margin_from", 0.85)}
    listed = {m["id"]: m for m in res.get("margins", [])}
    bad = sorted((narrow ^ set(listed)) | {k for k, m in listed.items() if "not described" in (m["consequence"], m["confirmed_by"])})
    r.add("calc.narrow_margins_explained", not bad, "not listed or not explained: %s" % ", ".join(bad))
    guide = read(pack, "operation/operating-guide.md")
    p = params_of(pack)
    need = ["%s kg" % cut_fmt(p["duty"]["user_mass"]), "%s mm" % cut_fmt(p["controlled"]["work_max"]), "fingers off the table"]
    r.add("calc.operating_limits_stated", all(x in guide for x in need), "the operating guide must state: %s" % ", ".join(need))


def check_okh_nameplate(pack, r, man):
    okh = read(pack, "okh.yml")
    keys = set(re.findall(r"^([a-z-]+):", okh, re.M))
    errs = ["okh.yml lacks %s" % k for k in OKH_FIELDS if k not in keys]
    for s in ("hardware: CERN-OHL-S-2.0", "documentation: CC-BY-SA-4.0", "ac-build-pack-docs"):
        if s not in okh:
            errs.append("okh.yml lacks %r" % s)
    for k in ("bom", "manufacturing-instructions", "user-manual"):
        m = re.search(r"^%s: (\S+)" % k, okh, re.M)
        if m and not os.path.exists(os.path.join(pack, m.group(1))):
            errs.append("okh.yml %s points to a missing file" % k)
    r.add("okh.fields", not errs, "; ".join(errs))
    plate = read(pack, DWG + "nameplate.svg")
    pid = (man or {}).get("id", "")
    errs = []
    for s in ("%s revision %s" % (pid, (man or {}).get("revision")), "CERN-OHL-S-2.0", "Maker:", "Build date:",
              "https://karlsullivan.github.io/Applied-Commons/pack-%s.html" % pid.lower()):
        if s not in plate:
            errs.append("nameplate lacks %r" % s)
    kg = "%s kg" % cut_fmt(params_of(pack)["duty"]["user_mass"])
    if kg not in plate:
        errs.append("nameplate lacks the rated user %s" % kg)
    r.add("nameplate.fields", not errs, "; ".join(errs))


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
        revs = re.findall(r"^### Revision ([A-Z]+)\b", review, re.M)
        if not revs or revs[-1] != man.get("revision"):
            errs.append("build-ready claimed without a review of revision %s" % man.get("revision"))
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
    for rel in all_files(pack):
        if rel.endswith((".md", ".html")) and re.search(r"\bverified\b", read(pack, rel), re.I):
            errs.append("%s uses the word verified" % rel)
    r.add("status.no_unearned_claims", not errs, "; ".join(errs))


def has_evidence(pack):
    return any(f.startswith("evidence/") and f != "evidence/README.md" for f in all_files(pack))


def check_offline(pack, r):
    page = read(pack, "pack.html")
    bad = re.findall(r'(?:src|srcset)\s*=\s*"(?:https?:)?//[^"]*"|<link[^>]+href="(?:https?:)?//[^"]*"|@import|url\(\s*["\']?(?:https?:)?//', page)
    r.add("offline.no_external_loads", not bad, "external loads: %s" % bad[:3] if bad else "")
    missing = [s for s in ("Bill of materials", "Cut list", "Assembly", "Commissioning", "HS-001", "not released for construction") if s not in page]
    r.add("offline.complete", not missing, "pack.html lacks: %s" % ", ".join(missing) if missing else "")


def check_research(pack, r):
    rel = os.path.join(pack, "research", "G-01-adopt-screen.md")
    errs = []
    if not os.path.exists(rel):
        errs.append("research/G-01-adopt-screen.md missing")
    else:
        with open(rel, encoding="utf-8") as f:
            txt = f.read()
        heads = re.findall(r"^## (.+)$", txt, re.M)
        if not heads or heads[0].strip() != "What AC already holds":
            errs.append("G-01 must open with the section 'What AC already holds'")
    r.add("research.ac_holdings_first", not errs, "; ".join(errs))


def check_private(pack, r):
    terms = [t.strip().lower() for t in os.environ.get("AC_PRIVATE_TERMS", "").split(",") if t.strip()]
    hits = []
    files = [os.path.join(pack, f) for f in all_files(pack) if not f.endswith((".stl", ".pdf", ".dxf"))]
    for path in files:
        with open(path, encoding="utf-8") as f:
            txt = f.read().lower()
        hits += ["%s in %s" % (t, os.path.relpath(path, pack)) for t in terms
                 if re.search(r"(?<!\w)%s(?!\w)" % re.escape(t), txt)]
    r.add("privacy.no_private_terms", not hits, "; ".join(hits[:5]))


def run(pack):
    r = Report()
    man = check_manifest(pack, r)
    check_rebuild(pack, r)
    try:
        bom_rows = check_bom(pack, r)
        check_consistency(pack, r, bom_rows, man)
        check_calculations(pack, r)
        check_okh_nameplate(pack, r, man)
    except (OSError, KeyError, ValueError, IndexError) as e:
        r.add("files.readable", False, "%s: %s" % (type(e).__name__, e))
    else:
        r.add("files.readable", True)
    try:
        check_status(pack, r, man)
        check_offline(pack, r)
        check_research(pack, r)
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
