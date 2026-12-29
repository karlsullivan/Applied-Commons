# SPDX-License-Identifier: GPL-3.0-or-later
"""What code writes in an engineering pack revision, so that no number is copied by hand.

- Results: engineering/calculations/results.json and results.md from checks.json (packcalc.py).
- Tables: materials/cut-list.csv and stock-plan.csv from design/parts.csv and materials/stock.json;
  the price columns of materials/bom.csv from materials/prices.csv.
- Text: a value mark such as {{p.shelf.span}} in a Markdown file becomes the value itself.
- QC: what a finished revision's files say about each other (qc).

    python3 packfill.py FOLDER PACK REVISION          the QC report; exit 1 when a file must change
    python3 packfill.py --marks FOLDER                every value mark the folder's files offer

accalc/, packcalc.py, packmodel.py and packdata.py stand beside this file."""
import csv
import io
import json
import math
import os
import re
import sys
from decimal import ROUND_HALF_UP, Decimal

import packcalc
import packdata
from accalc import stock as _stock

STOCK_SHEET = "materials/stock.json"
STOCK_FORMAT = "ac-pack-stock/1"
PARTS = "design/parts.csv"
BOM, PRICES, CUT, PLAN = packdata.BOM, packdata.PRICES, packdata.CUT, packdata.STOCK
TESTS = "commissioning/acceptance-tests.md"
MARK = re.compile(r"\{\{\s*([^{}|]+?)\s*(?:\|\s*(\d)\s*)?\}\}")
#: Files whose numbers are records or other people's words, not this design's values.
UNMARKED = ("sources/", "ATTRIBUTION.md", "CHANGELOG.md", "LICENSE.md", "evidence/", "engineering/review.md",
            packcalc.REPORT, "design/model-report.md")
UNITS = r"mm|cm|m|kg|g|kN|N|kNm|Nm|N m|N mm|N/mm2|MPa|GPa|degC|°C|W|V|A|L|l|h|min|EUR|%"
QUANTITY = re.compile(r"(?<![\w.,/x×-])(\d+(?:\.\d+)?)\s?(" + UNITS + r")(?![\w²³/])")

GUIDE = """Value marks: never type a number that this pack's own files hold. Write its mark and code puts the
value there, now and whenever it changes. {{p.duty.load}} a parameter by its path; {{v.beam.M_udl}} a calculated
value; {{c.C1.value}}, {{c.C1.limit}}, {{c.C1.unit}} and {{c.C1.used}} (percent) a check; {{part.P01.length_mm}} a
column of design/parts.csv; {{b.PLY18.purchase_qty}} a column of materials/bom.csv; {{cost.known_total}},
{{cost.unpriced}} (how many lines have no price). {{p.duty.load|1}} gives one decimal. A mark gives the number alone:
write the unit after it. 'python3 tools/packfill.py --marks pack' lists the marks. Numbers that are not this pack's
values (a drill size, a waiting time, a source's figure) are typed, with their reason or source."""

STOCK_GUIDE = """materials/stock.json says which bought stock each part of design/parts.csv is cut from; code makes the
cut list and the stock plan from it. {"format": "ac-pack-stock/1", "kerf_mm": 3, "stocks": [{"item": "PLY18",
"kind": "sheet", "length_mm": 1525, "width_mm": 1525, "trim_mm": 5, "parts": ["P01", "P02"], "grain": ["P02"]},
{"item": "T45X95", "kind": "length", "length_mm": 3600, "trim_mm": 10, "parts": ["P03"]}], "not_cut": {"P09": "a bought
bolt"}}. "item" is the BOM item code. Every part is in one stock's "parts" or in "not_cut" with the reason. "grain"
lists the parts whose length runs along the sheet."""


def rows_of(text):
    return list(csv.DictReader(io.StringIO(text or "")))


def _csv(head, rows):
    out = io.StringIO()
    w = csv.DictWriter(out, head, lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue()


def _float(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


# ---- tables ------------------------------------------------------------------------

def cut_files(parts_text, stock_text, bom_text):
    """({cut list, stock plan}, errors) from the model's parts list and the stock sheet."""
    try:
        sheet = json.loads(stock_text)
    except ValueError as e:
        return {}, [f"{STOCK_SHEET} is not JSON: {e}"]
    if not isinstance(sheet, dict) or sheet.get("format") != STOCK_FORMAT:
        return {}, [f"{STOCK_SHEET}: format must be {STOCK_FORMAT!r}"]
    parts = {r["item"]: r for r in rows_of(parts_text)}
    bom = {r["item"]: r for r in rows_of(bom_text)}
    errors, used, cuts, plan = [], {}, [], []
    kerf = _float(sheet.get("kerf_mm", 3))
    not_cut = sheet.get("not_cut") if isinstance(sheet.get("not_cut"), dict) else {}
    for pid, why in not_cut.items():
        used[pid] = "not_cut"
        if not str(why).strip():
            errors.append(f"{STOCK_SHEET}: not_cut {pid} needs its reason")
    if kerf is None or kerf < 0:
        errors.append(f"{STOCK_SHEET}: kerf_mm must be a number")
        kerf = 0
    for s in sheet.get("stocks") or []:
        item = str((s or {}).get("item") or "")
        length, width, trim = (_float(s.get(k)) for k in ("length_mm", "width_mm", "trim_mm"))
        trim = 0.0 if trim is None else trim
        if item not in bom:
            errors.append(f"{STOCK_SHEET}: {item!r} is not an item of {BOM}")
            continue
        if s.get("kind") not in ("length", "sheet") or not length or (s.get("kind") == "sheet" and not width):
            errors.append(f"{STOCK_SHEET}: {item} needs kind 'length' with length_mm, or 'sheet' with length_mm and width_mm")
            continue
        pieces = []
        for pid in s.get("parts") or []:
            p = parts.get(pid)
            if p is None:
                errors.append(f"{STOCK_SHEET}: {item} lists {pid}, which is not in {PARTS}")
                continue
            if pid in used:
                errors.append(f"{STOCK_SHEET}: {pid} is listed twice")
                continue
            used[pid] = item
            cuts.append({"part": pid, "name": p["name"], "material": item, "qty": p["qty"], "length_mm": p["length_mm"],
                         "width_mm": p["width_mm"], "thickness_mm": p["thickness_mm"],
                         "stock_mm": packcalc.fmt(length), "per_stock_piece": "", "notes": ""})
            pieces += [(pid, float(p["length_mm"]), float(p["width_mm"] or 0))] * int(p["qty"])
        if not pieces:
            continue
        try:
            if s["kind"] == "length":
                got = _stock.cut_lengths([(i, ln) for i, ln, _ in pieces], length, kerf, trim)
                for n, b in enumerate(got["boards"], 1):
                    plan.append({"stock": item, "board": n, "stock_length_mm": packcalc.fmt(length),
                                 "cuts": " + ".join(f"{i} {packcalc.fmt(ln)}" for i, ln in b["pieces"]),
                                 "used_mm": packcalc.fmt(round(b["used"], 1)), "end_trim_mm": packcalc.fmt(trim),
                                 "offcut_mm": packcalc.fmt(round(b["offcut"], 1))})
            else:
                along = set(s.get("grain") or [])
                got = _stock.sheet_layout([(i, ln, w, i in along) for i, ln, w in pieces], (length, width), kerf, trim)
                for n, laid in enumerate(got["sheets"], 1):
                    end = max(x + a for _, x, _, a, _ in laid)
                    plan.append({"stock": item, "board": n, "stock_length_mm": packcalc.fmt(length),
                                 "cuts": " + ".join(f"{i} {packcalc.fmt(a)} x {packcalc.fmt(b)} at {packcalc.fmt(round(x))},"
                                                    f"{packcalc.fmt(round(y))}" for i, x, y, a, b in laid),
                                 "used_mm": packcalc.fmt(round(end, 1)), "end_trim_mm": packcalc.fmt(trim),
                                 "offcut_mm": packcalc.fmt(max(round(length - trim - end, 1), 0))})
        except ValueError as e:
            errors.append(f"{STOCK_SHEET}: {item}: {e}")
            continue
        line, count = bom[item], got["count"]
        bought, unit = _float(line.get("purchase_qty")), (line.get("purchase_unit") or "").strip().lower()
        if unit in ("m", "metre", "metres", "meter", "meters"):
            need = count * length / 1000
        elif re.search(r"\b(sheets?|boards?|lengths?|pcs|pieces?|planks?|bars?)\b", unit):
            need = count
        else:
            need = None
        if bought is not None and need is not None and bought + 1e-6 < need:
            errors.append(f"{BOM}: {item} buys {packcalc.fmt(bought)} {unit}; the stock plan needs {packcalc.fmt(need)}")
    for pid in parts:
        if pid not in used:
            errors.append(f"{STOCK_SHEET}: {pid} ({parts[pid]['name']}) is in no stock and not in not_cut")
    if errors:
        return {}, errors[:12]
    order = list(parts)
    cuts.sort(key=lambda r: order.index(r["part"]))
    return {CUT: _csv(packdata.HEADERS[CUT], cuts), PLAN: _csv(packdata.HEADERS[PLAN], plan)}, []


def priced_bom(bom_text, prices_text):
    """materials/bom.csv with its price columns filled from materials/prices.csv."""
    prices = {(r.get("item") or "").strip(): r for r in rows_of(prices_text)}
    rows = rows_of(bom_text)
    for r in rows:
        p = prices.get((r.get("item") or "").strip()) or {}
        price, qty = (p.get("unit_price_eur") or "").strip(), (r.get("purchase_qty") or "").strip()
        r["unit_price_eur"] = r["line_total_eur"] = ""
        if _float(price) is not None and _float(qty) is not None:
            r["unit_price_eur"] = price
            r["line_total_eur"] = str((Decimal(price) * Decimal(qty)).quantize(Decimal("0.01"), ROUND_HALF_UP))
        for k in ("vat", "price_date", "supplier"):
            r[k] = (p.get(k) or "").strip()
    return _csv(packdata.HEADERS[BOM], rows)


# ---- value marks ----------------------------------------------------------------------

def _leaves(node, path=""):
    if isinstance(node, dict) and "value" in node:
        yield path, node["value"], str(node.get("unit") or "")
    elif isinstance(node, dict):
        for k, v in node.items():
            yield from _leaves(v, f"{path}.{k}" if path else k)


def marks(files):
    """{mark: (value, unit)} of everything a text of this revision may name."""
    out = {}
    try:
        for path, v, unit in _leaves(json.loads(files.get(packdata.PARAMS) or "{}")):
            if isinstance(v, (int, float, str)) and not isinstance(v, bool):
                out[f"p.{path}"] = (v, unit)
    except (ValueError, AttributeError):
        pass
    try:
        res = json.loads(files.get(packcalc.RESULTS) or "{}")
        for k, v in (res.get("values") or {}).items():
            out[f"v.{k}"] = (v["value"], v["unit"])
        for c in res.get("checks") or []:
            unit = str(c.get("unit") or "")
            for k in ("value", "limit"):
                if _float(c.get(k)) is not None:
                    out[f"c.{c['id']}.{k}"] = (float(c[k]), unit)
            out[f"c.{c['id']}.unit"] = (unit, "")
            if c.get("utilisation") is not None:
                out[f"c.{c['id']}.used"] = (round(c["utilisation"] * 100), "%")
    except (ValueError, AttributeError, KeyError, TypeError):
        pass
    for prefix, path in (("part", PARTS), ("b", BOM)):
        for r in rows_of(files.get(path)):
            for k, v in r.items():
                if k and k != "item" and r.get("item") and isinstance(v, str) and v.strip():
                    unit = "mm" if k.endswith("_mm") else "EUR" if k.endswith("_eur") else ""
                    out[f"{prefix}.{r['item']}.{k}"] = (v.strip() if _float(v) is None else float(v), unit)
    bom = rows_of(files.get(BOM))
    if bom and PRICES in files:
        totals = [_float(r.get("line_total_eur")) for r in bom]
        out["cost.known_total"] = (round(sum(t for t in totals if t is not None), 2), "EUR")
        out["cost.unpriced"] = (sum(t is None for t in totals), "")
        out["cost.lines"] = (len(bom), "")
    return out


def shown(value, digits=None, unit=""):
    if isinstance(value, str):
        return value
    if digits is not None:
        return f"{value:.{int(digits)}f}"
    if unit == "EUR":
        return f"{value:.2f}"
    return packcalc.fmt(value)


def fill_text(text, held):
    """(the text with its marks replaced, the marks that name nothing)."""
    gone = []

    def put(m):
        name = m.group(1)
        if name not in held:
            gone.append(name)
            return f"[value missing: {name}]"
        value, unit = held[name]
        return shown(value, m.group(2), unit)
    return MARK.sub(put, text), gone


def typed_values(path, text, held):
    """Numbers typed in a text although a parameter or a calculated value of the pack holds them. Small
    numbers are left alone: a 5 mm drill is not a 5 mm clearance."""
    if path.startswith(UNMARKED) or not path.endswith(".md"):
        return []
    known = {}
    for name, (value, unit) in held.items():
        if name[:2] in ("p.", "v.") and isinstance(value, (int, float)) and abs(value) >= 20 and unit:
            known.setdefault((packcalc.fmt(value), unit.replace(" ", "")), name)
    said = []
    for m in QUANTITY.finditer(MARK.sub("", text)):
        name = known.get((packcalc.fmt(float(m.group(1))), m.group(2).replace(" ", "")))
        if name:
            said.append(f"{path}: '{m.group(0)}' is {{{{{name}}}}}")
    return list(dict.fromkeys(said))


# ---- filling a stage or a folder ---------------------------------------------------------

def derive(files, earlier, pack, revision):
    """What code writes for a stage's files: ({path: text}, errors). ``earlier`` are the accepted files."""
    all_ = {**(earlier or {}), **files}
    out, errors = {}, []
    if packcalc.SHEET in files:
        if packdata.PARAMS not in all_:
            errors.append(f"{packcalc.SHEET} needs {packdata.PARAMS}")
        else:
            res, made = packcalc.derive(all_[packdata.PARAMS], files[packcalc.SHEET], all_.get(packcalc.MODEL), pack, revision)
            errors += [f"{packcalc.SHEET}: {e}" for e in res["errors"][:8]]
            out.update(made)
    if STOCK_SHEET in files and BOM in all_:
        if PARTS in all_:
            made, said = cut_files(all_[PARTS], files[STOCK_SHEET], all_[BOM])
            out.update(made)
            errors += said
        else:
            errors.append(f"{STOCK_SHEET} needs {PARTS}")
    if PRICES in files and BOM in all_:
        out[BOM] = priced_bom(all_[BOM], files[PRICES])
    return out, errors


def missing_marks(files, earlier, derived=None):
    """The value marks in a stage's texts that name nothing the pack holds."""
    held = marks({**(earlier or {}), **files, **(derived or {})})
    said = []
    for path, text in sorted(files.items()):
        if path.endswith(".md"):
            said += [f"{path}: no value {{{{{n}}}}}" for n in dict.fromkeys(fill_text(text, held)[1])]
    return said


def fill_folder(files, pack, revision):
    """Everything code writes in a whole revision: ({path: text that changes}, errors)."""
    out, errors = derive(files, {}, pack, revision)
    held = marks({**files, **out})
    for path, text in files.items():
        if path.endswith(".md") and MARK.search(out.get(path, text)):
            out[path], gone = fill_text(out.get(path, text), held)
            errors += [f"{path}: no value {{{{{n}}}}}" for n in dict.fromkeys(gone)]
    return out, errors


# ---- the QC of a whole revision ------------------------------------------------------------

def qc(files, pack, revision):
    """(must change, for the reader): what a revision's files say about each other. The first are
    contradictions code is sure of; the second are places a reviewer should look."""
    must, look = [], []
    md = {p: t for p, t in files.items() if p.endswith(".md") and not p.startswith(UNMARKED)}
    for path, text in sorted(files.items()):
        if path.endswith((".md", ".csv")) and path != "engineering/review.md":
            for m in dict.fromkeys(re.findall(r"\{\{[^{}]*\}\}|\[value missing: [^\]]*\]|\bTBD\b|\bTODO\b", text)):
                must.append(f"{path}: unfinished text {m}")
    checks = set()
    try:
        for path in (packcalc.RESULTS, packcalc.MODEL):  # a text may name a check of either
            checks |= {str(c.get("id")) for c in json.loads(files.get(path) or "{}").get("checks") or []}
    except (ValueError, KeyError, TypeError, AttributeError):
        pass
    tests = set(re.findall(r"^\|\s*\**(T\d+[a-z]?)\b", files.get(TESTS) or "", re.M))
    parts = {r.get("item"): r for r in rows_of(files.get(PARTS))}
    for path, text in sorted(md.items()):
        if tests and path != TESTS:
            for t in sorted(set(re.findall(r"\btests?\s+(T\d+[a-z]?)\b", text, re.I)) - tests):
                must.append(f"{path}: names test {t}, which {TESTS} does not hold")
        if checks:
            for c in sorted(set(re.findall(r"\bchecks?\s+(C\d+[a-z]?)\b", text, re.I)) - checks):
                must.append(f"{path}: names check {c}, which {packcalc.RESULTS} does not hold")
        if parts:
            for p in sorted(set(re.findall(r"\bP\d{2}\b", text)) - set(parts)):
                must.append(f"{path}: names part {p}, which {PARTS} does not hold")
    if parts and BOM in files and STOCK_SHEET not in files and CUT in files:
        cut = {r.get("part") for r in rows_of(files[CUT])}
        gone = sorted(set(parts) - cut)
        if gone:
            look.append(f"{CUT}: parts of the model not in the cut list: {', '.join(gone[:12])}")
    build = files.get("construction/instructions.md") or ""
    if build and parts:
        named = {p for p, r in parts.items()
                 if re.search(r"\b%s\b" % p, build) or str(r.get("name") or "\0").split(",")[0].lower() in build.lower()}
        for said, shapes in ((must, ("box",)), (look, ("cylinder",))):  # a fixing may be named by its kind
            gone = [f"{p} {r['name']}" for p, r in parts.items() if p not in named and r.get("shape") in shapes]
            if gone:
                said.append("construction/instructions.md never uses: " + ", ".join(gone[:12]))
    held = marks(files)
    known = {(packcalc.fmt(x), u.replace(" ", "")) for v, u in held.values() if isinstance(v, (int, float))
             for x in (v, round(v, 1), round(v))}  # a mark may give fewer decimals
    for path, text in sorted(md.items()):
        odd = [m.group(0) for m in QUANTITY.finditer(text) if float(m.group(1)) >= 10 and
               (packcalc.fmt(float(m.group(1))), m.group(2).replace(" ", "")) not in known]
        if odd:
            look.append(f"{path}: numbers no parameter, calculation, part or BOM line holds: "
                        + ", ".join(list(dict.fromkeys(odd))[:25]))
    first = {}
    for path, text in sorted(md.items()):
        for para in re.split(r"\n\s*\n", text):
            words = " ".join(para.split())
            if len(words) < 200 or words.startswith("|"):
                continue
            if words in first and first[words] != path:
                look.append(f"{path} repeats a paragraph of {first[words]}: '{words[:80]}'")
            first.setdefault(words, path)
    return list(dict.fromkeys(must)), list(dict.fromkeys(look))


def read_folder(folder):
    out = {}
    for root, _, names in os.walk(folder):
        for n in names:
            path = os.path.relpath(os.path.join(root, n), folder).replace(os.sep, "/")
            if path.endswith((".md", ".csv", ".json")) and "accalc/" not in path:
                with open(os.path.join(root, n), encoding="utf-8", errors="replace") as f:
                    out[path] = f.read()
    return out


def main(argv):
    if len(argv) == 3 and argv[1] == "--marks":
        for name, (value, unit) in marks(read_folder(argv[2])).items():
            print(f"{{{{{name}}}}} = {shown(value, None, unit)} {unit}")
        return 0
    if len(argv) != 4:
        print(__doc__)
        return 2
    must, look = qc(read_folder(argv[1]), argv[2], argv[3])
    print("\n".join([f"FAIL {x}" for x in must] + [f"LOOK {x}" for x in look]) or "ok")
    return 1 if must else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
