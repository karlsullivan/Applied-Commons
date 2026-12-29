# SPDX-License-Identifier: GPL-3.0-or-later
"""The calculation sheet of an engineering pack revision (format ac-pack-calc/1).

engineering/calculations/checks.json names the constants, the calculation
methods and the pass conditions of a design. This module works them out from
design/parameters.json, design/model.json and the Applied Commons calculation
library (accalc), and writes results.json and results.md. Nobody does
arithmetic by hand, and no code from the pack runs.

    python3 packcalc.py PACK_FOLDER PACK REVISION            report; exit 1 on an error or a failing check
    python3 packcalc.py PACK_FOLDER PACK REVISION --write    also write results.json and results.md
    python3 packcalc.py --guide                              the format, with a worked example
    python3 packcalc.py --methods [WORD ...]                 the library's methods (those that name a word)

accalc/ and packmodel.py stand beside this file."""
import ast
import hashlib
import inspect
import json
import math
import os
import sys

import accalc
import packmodel
from accalc.method import METHODS

FORMAT = "ac-pack-calc/1"
SHEET = "engineering/calculations/checks.json"
RESULTS = "engineering/calculations/results.json"
REPORT = "engineering/calculations/results.md"
PARAMS = "design/parameters.json"
MODEL = "design/model.json"
SENSES = {"max": "value <= limit", "min": "value >= limit"}
#: Library modules a sheet may take constants from ("@timber.C24").
CONSTANTS = ("timber", "fasteners", "wind", "workshop", "aquaculture")

GUIDE = r'''# The calculation sheet: engineering/calculations/checks.json (format ac-pack-calc/1)

You choose the methods, the inputs and the pass conditions. packcalc.py does the arithmetic and
writes results.json and results.md from this file. Do not write numbers you worked out yourself.

    {"format": "ac-pack-calc/1",
     "constants": {
      "gamma_Q": {"value": 1.5, "unit": "-", "source": "EN 1990 Table A1.2(B)"},
      "k_mod": {"value": 0.8, "unit": "-", "source": "EN 1995-1-1 Table 3.1, solid timber, medium term"}},
     "values": [
      {"id": "Q_d", "what": "design load on the shelf", "expr": "=gamma_Q * duty.load", "unit": "N",
       "basis": "EN 1990 eq. (6.10)"},
      {"id": "sec", "what": "section of the board", "method": "timber.rect",
       "inputs": {"b": "=shelf.width", "h": "=shelf.thickness"}, "unit": "mm"},
      {"id": "beam", "what": "bending of the board", "method": "timber.simple_beam",
       "inputs": {"L": "=shelf.span", "E": 11000, "I": "=sec.I", "Q": "=Q_d"}, "unit": "N mm",
       "notes": {"E": "EN 338 C24, E_0,mean"}},
      {"id": "f_md", "what": "design bending strength", "method": "timber.fm_d",
       "inputs": {"grade": "@timber.C24", "k_mod": "=k_mod", "h": "=shelf.thickness"}, "unit": "N/mm2"}],
     "checks": [
      {"id": "C1", "what": "the shelf board does not break in bending", "covers": "Required performance",
       "value": "=beam.M_udl / sec.W", "limit": "=f_md", "sense": "max", "unit": "N/mm2"}],
     "assumptions": ["the load is spread evenly over the board"]}

- "constants": every number that is not in design/parameters.json, with its unit and source.
- "values", worked out in order. Each has an id, what it is, a unit, and either
  - "method" and "inputs": a method of the library (tools/METHODS-INDEX.md lists them), or
  - "expr" and "basis": your own expression, with the standard and clause or the principle it is from.
  Use a library method where there is one.
- An input is "=expression", a list of them, a number with its source in that value's "notes",
  true/false, a word the method asks for ("medium"), or "@timber.C24" (a constant of the library).
- An expression uses parameters by their path (duty.load), constants and earlier values by their id,
  and, from design/model.json, zmax('part'), dist('point', 'point') and P.point.z. A method that
  gives several results has them by name (beam.M_udl), or by place (shear.v1, shear.v2).
- "checks": "sense" is "max" (the value must not exceed the limit) or "min" (it must reach it).
  "covers" names the requirement or failure mode of design-basis.md the check answers. A check must be
  able to fail: its value has to depend on the design's parameters.
- A check that fails stays, and 'gaps' says what the design must change. Never loosen a limit.
'''


class SheetError(ValueError):
    pass


def _slug(name):
    return isinstance(name, str) and name.replace("_", "a").isalnum() and not name[0].isdigit()


def _names(expr):
    """The dotted names an expression reads, and whether it reads the model."""
    tree = ast.parse(expr[1:].strip(), mode="eval")
    inner = {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    called = {id(n.func) for n in ast.walk(tree) if isinstance(n, ast.Call)}
    names, model = set(), any(isinstance(n, ast.Constant) and isinstance(n.value, str) for n in ast.walk(tree))
    for n in ast.walk(tree):
        if isinstance(n, (ast.Name, ast.Attribute)) and id(n) not in inner and id(n) not in called:
            parts, _ = packmodel._dotted(n)
            if parts:
                names.add(".".join(parts))
                model = model or parts[0] == "P"
    return names, model


def _flat(vid, out):
    """A method's result as named numbers."""
    if isinstance(out, bool):
        return {}
    if isinstance(out, (int, float)):
        return {vid: float(out)}
    items = out.items() if isinstance(out, dict) else (
        ((f"v{n}", v) for n, v in enumerate(out, 1)) if isinstance(out, (list, tuple)) else ())
    return {f"{vid}.{k}": float(v) for k, v in items if isinstance(v, (int, float)) and not isinstance(v, bool)}


class _Sheet:
    def __init__(self, params, model):
        self.scope = packmodel._Scope(params)
        if model:
            res = packmodel.resolve(params, model)
            if not res["errors"]:
                self.scope.points = {k: list(v) for k, v in res["points"].items()}
                self.scope.boxes = {p["id"]: p["box"] for p in res["parts"]}
        self.live = {}  # name -> whether it depends on the design (a parameter or the model)
        self.units = {}

    def depends(self, v):
        if isinstance(v, (list, tuple)):
            return any(self.depends(x) for x in v)
        if not (isinstance(v, str) and v.startswith("=")):
            return False
        try:
            names, model = _names(v)
        except (SyntaxError, ValueError):
            return False
        return model or any(self.live.get(n, n not in self.scope.let) for n in names)

    def number(self, v, where):
        return packmodel.value(v, self.scope, where)

    def argument(self, v, where):
        if isinstance(v, (list, tuple)):
            return [self.argument(x, where) for x in v]
        if isinstance(v, str) and v.startswith("="):
            return self.number(v, where)
        if isinstance(v, str) and v.startswith("@"):
            module, _, name = v[1:].partition(".")
            held = getattr(getattr(accalc, module, None), name, None) if module in CONSTANTS else None
            if held is None or callable(held) or name.startswith("_"):
                raise SheetError(f"{where}: {v!r} is not a constant of the library")
            return held
        if isinstance(v, (bool, int, float, str)):
            return v
        raise SheetError(f"{where}: {v!r} is not an input")


def _literal(v):
    if isinstance(v, (list, tuple)):
        return any(_literal(x) for x in v)
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def resolve(params, sheet, model=None):
    """The sheet worked out: {'errors', 'constants', 'values', 'checks', 'assumptions'}."""
    out = {"errors": [], "constants": [], "values": [], "checks": [], "assumptions": []}
    err = out["errors"].append
    if not isinstance(sheet, dict) or sheet.get("format") != FORMAT:
        err(f"format must be {FORMAT!r}")
        return out
    if not isinstance(params, dict):
        err(f"{PARAMS} must be one JSON object")
        return out
    s = _Sheet(params, model)
    out["assumptions"] = [str(a) for a in sheet.get("assumptions") or [] if str(a).strip()]
    constants = sheet.get("constants") or {}
    if not isinstance(constants, dict):
        err("'constants' must be an object: name to {value, unit, source}")
        constants = {}
    for name, c in constants.items():
        if not _slug(name) or name in params or name == "P":
            err(f"constant {name!r}: use a short name of letters, digits and _ that no parameter has")
            continue
        if not isinstance(c, dict) or isinstance(c.get("value"), bool) or not isinstance(c.get("value"), (int, float)) \
                or not str(c.get("unit") or "").strip() or not str(c.get("source") or "").strip():
            err(f"constant {name}: needs a number 'value', a 'unit' and a 'source'")
            continue
        s.scope.let[name], s.live[name] = float(c["value"]), False
        out["constants"].append({"id": name, "value": float(c["value"]), "unit": c["unit"], "source": c["source"]})
    for n, v in enumerate(sheet.get("values") or [], 1):
        vid = v.get("id") if isinstance(v, dict) else None
        where = f"value {vid or n}"
        if not _slug(vid) or vid in s.scope.let or vid in params or vid == "P" or any(
                k.startswith(vid + ".") for k in s.scope.let):
            err(f"{where}: needs its own id of letters, digits and _ that no parameter or earlier value has")
            continue
        row = {"id": vid, "what": str(v.get("what") or ""), "unit": str(v.get("unit") or "")}
        if not row["what"] or not row["unit"]:
            err(f"{where}: needs 'what' and 'unit' ('-' for a ratio)")
        try:
            if v.get("method"):
                fn = METHODS.get(v["method"])
                if fn is None:
                    raise SheetError(f"{where}: no method {v['method']!r} (packcalc.py --methods lists them)")
                inputs = v.get("inputs") if isinstance(v.get("inputs"), dict) else {}
                notes = v.get("notes") if isinstance(v.get("notes"), dict) else {}
                for k, x in inputs.items():
                    if _literal(x) and not str(notes.get(k) or "").strip():
                        raise SheetError(f"{where}: input {k} is a bare number: take it from a parameter or a "
                                         f"constant, or give its source in notes.{k}")
                args = {k: s.argument(x, f"{where} input {k}") for k, x in inputs.items()}
                try:
                    inspect.signature(fn).bind(**args)
                except TypeError as e:
                    raise SheetError(f"{where}: {v['method']}{inspect.signature(fn)}: {e}") from e
                got = _flat(vid, fn(**args))
                live = any(s.depends(x) for x in inputs.values())
                row.update(method=v["method"], basis=fn.method["basis"], inputs=args, notes=notes,
                           assumptions=fn.method["assumptions"], limits=fn.method["limits"])
            elif v.get("expr"):
                if not str(v.get("basis") or "").strip():
                    raise SheetError(f"{where}: an expression needs its 'basis' (the clause or principle)")
                got = {vid: s.number(v["expr"], where)}
                live = s.depends(v["expr"])
                row.update(expr=v["expr"][1:].strip(), basis=str(v["basis"]))
            else:
                raise SheetError(f"{where}: needs 'method' with 'inputs', or 'expr' with 'basis'")
        except (SheetError, packmodel.ModelError) as e:
            err(str(e))
            continue
        except (ValueError, TypeError, ZeroDivisionError, KeyError, IndexError, OverflowError) as e:
            err(f"{where}: {type(e).__name__}: {e}")
            continue
        if not got or not all(math.isfinite(x) for x in got.values()):
            err(f"{where}: gives no finite number")
            continue
        s.scope.let.update(got)
        s.live.update(dict.fromkeys(got, live))
        row["results"] = got
        out["values"].append(row)
    seen = set()
    for n, c in enumerate(sheet.get("checks") or [], 1):
        cid = str((c or {}).get("id") or "") if isinstance(c, dict) else ""
        where = f"check {cid or n}"
        if not cid or cid in seen:
            err(f"{where}: needs its own id")
            continue
        seen.add(cid)
        gone = [k for k in ("what", "covers", "unit") if not str(c.get(k) or "").strip()]
        if gone or c.get("sense") not in SENSES:
            err(f"{where}: needs {', '.join(gone + ([] if c.get('sense') in SENSES else ['sense (max or min)']))}")
            continue
        try:
            value, limit = s.number(c.get("value"), where + " value"), s.number(c.get("limit"), where + " limit")
        except packmodel.ModelError as e:
            err(str(e))
            continue
        if not s.depends(c["value"]) and not s.depends(c["limit"]):
            err(f"{where}: cannot fail: neither its value nor its limit depends on a parameter or the model")
            continue
        if str(c["value"]).replace(" ", "") == str(c["limit"]).replace(" ", ""):
            err(f"{where}: cannot fail: it compares a value with itself")
            continue
        a, b = (value, limit) if c["sense"] == "max" else (limit, value)
        ok = a <= b + 1e-9 * max(abs(a), abs(b))
        out["checks"].append({"id": cid, "what": c["what"], "covers": c["covers"], "value": value, "limit": limit,
                              "unit": c["unit"], "sense": c["sense"], "pass": ok,
                              "utilisation": round(a / b, 4) if b > 0 and a >= 0 else None,
                              "value_from": str(c["value"]).lstrip("= "), "limit_from": str(c["limit"]).lstrip("= ")})
    if not out["checks"] and not out["errors"]:
        err("the sheet has no checks")
    return out


def fmt(x, digits=4):
    """A number as the documents show it: whole numbers whole, others to four significant digits."""
    if x is None:
        return ""
    if float(x).is_integer() and abs(x) < 1e15:
        return str(int(x))
    if abs(x) >= 10 ** (digits - 1):
        return str(int(round(x)))
    if abs(x) < 1e-3:
        return f"{x:.3g}"
    return f"{x:.{digits}g}"


def _cell(text):
    return str(text).replace("|", "/").replace("\n", " ")


def _shown(v):
    if isinstance(v, dict):
        return str(v.get("name") or "library values")
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(_shown(x) for x in v) + "]"
    return fmt(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else str(v)


def results(res, pack, revision, parameters_text):
    return {"pack": pack, "revision": revision,
            "parameters_sha256_12": hashlib.sha256(parameters_text.encode("utf-8")).hexdigest()[:12],
            "generated_by": f"packcalc ({FORMAT}), accalc version {accalc.VERSION}",
            "values": {k: {"value": x, "unit": v["unit"]} for v in res["values"] for k, x in v["results"].items()},
            "checks": res["checks"]}


def report_md(res, pack, revision):
    failing = [c["id"] for c in res["checks"] if not c["pass"]]
    out = [f"# Calculation results: {pack} revision {revision}", "",
           f"Generated from `{SHEET}` and `{PARAMS}` with the Applied Commons calculation library, version "
           f"{accalc.VERSION}. Calculated, not tested.", "",
           f"{len(res['checks'])} checks: " + (f"{len(failing)} fail ({', '.join(failing)})." if failing else "all pass."),
           "", "## Checks", "",
           "| Check | What must hold | Requirement or failure mode | Value | Limit | Unit | Used | Result |",
           "|---|---|---|---|---|---|---|---|"]
    for c in res["checks"]:
        used = "" if c["utilisation"] is None else f"{c['utilisation'] * 100:.0f}%"
        out.append(f"| {c['id']} | {_cell(c['what'])} | {_cell(c['covers'])} | {fmt(c['value'])} | "
                   f"{'at most' if c['sense'] == 'max' else 'at least'} {fmt(c['limit'])} | {_cell(c['unit'])} | {used} | "
                   f"{'pass' if c['pass'] else '**FAIL**'} |")
    out += ["", "## Working", "", "| Value | What | From | Inputs | Result | Unit | Basis |", "|---|---|---|---|---|---|---|"]
    for v in res["values"]:
        source = f"`{v['method']}`" if "method" in v else f"`{_cell(v['expr'])}`"
        inputs = "; ".join(f"{k} = {_shown(x)}" + (f" ({v['notes'][k]})" if v["notes"].get(k) else "")
                           for k, x in v.get("inputs", {}).items())
        got = "; ".join((k.split(".", 1)[1] + " = " if "." in k else "") + fmt(x) for k, x in v["results"].items())
        out.append(f"| {v['id']} | {_cell(v['what'])} | {source} | {_cell(inputs)} | {got} | {_cell(v['unit'])} | {_cell(v['basis'])} |")
    if res["constants"]:
        out += ["", "## Constants", "", "| Constant | Value | Unit | Source |", "|---|---|---|---|"]
        out += [f"| {c['id']} | {fmt(c['value'])} | {_cell(c['unit'])} | {_cell(c['source'])} |" for c in res["constants"]]
    said = list(res["assumptions"])
    for v in res["values"]:
        said += [f"`{v['method']}`: {a}" for a in list(v.get("assumptions", [])) + list(v.get("limits", []))]
    if said:
        out += ["", "## Assumptions and limits", ""] + [f"- {a}" for a in dict.fromkeys(said)]
    return "\n".join(out) + "\n"


def derive(parameters_text, sheet_text, model_text, pack, revision):
    """(resolved sheet, {path: text}); with errors no files."""
    try:
        params, sheet = json.loads(parameters_text), json.loads(sheet_text)
        model = json.loads(model_text) if model_text else None
    except ValueError as e:
        return {"errors": [f"not JSON: {e}"], "checks": [], "values": []}, {}
    res = resolve(params, sheet, model)
    if res["errors"]:
        return res, {}
    return res, {RESULTS: json.dumps(results(res, pack, revision, parameters_text), indent=1) + "\n",
                 REPORT: report_md(res, pack, revision)}


def methods_index(words=()):
    """The library's methods, one short entry each."""
    out = ["# Methods of the calculation library", "",
           f"accalc version {accalc.VERSION}. Constants: "
           + ", ".join(f"@{m}.{k}" for m in CONSTANTS for k, v in sorted(vars(getattr(accalc, m)).items())
                       if k.isupper() and not k.startswith(("HISTORY", "STATUS")) and isinstance(v, (dict, int, float))) + ".", ""]
    for name, fn in sorted(METHODS.items()):
        m = fn.method
        text = f"{name} {m['summary']} {m['basis']}".lower()
        if name == "report.check" or (words and not any(w.lower() in text for w in words)):
            continue
        out += [f"## {name}{inspect.signature(fn)}", m["summary"], f"Basis: {m['basis']}",
                "Inputs: " + "; ".join(f"{k}: {v}" for k, v in m["inputs"].items()), f"Gives: {m['output']}"]
        if m["limits"] or m["limitations"]:
            out.append("Limits: " + "; ".join(m["limits"] + m["limitations"]))
        out.append("")
    return "\n".join(out)


def example():
    """The guide's worked example, as the text of a checks.json."""
    block = GUIDE.split('\n    {"format"', 1)[1].split("\n\n- ", 1)[0]
    return "\n".join(ln[4:] if n else ln for n, ln in enumerate(('{"format"' + block).splitlines())) + "\n"


def read(folder, path):
    f = os.path.join(folder, path)
    if not os.path.isfile(f):
        return None
    with open(f, encoding="utf-8") as fh:
        return fh.read()


def main(argv):
    if argv[1:2] == ["--guide"]:
        print(GUIDE)
        return 0
    if argv[1:2] == ["--methods"]:
        print(methods_index(argv[2:]))
        return 0
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 3:
        print(__doc__)
        return 2
    folder, pack, revision = args
    params, sheet = read(folder, PARAMS), read(folder, SHEET)
    if params is None or sheet is None:
        print(f"needs {PARAMS} and {SHEET}")
        return 2
    res, files = derive(params, sheet, read(folder, MODEL), pack, revision)
    for e in res["errors"]:
        print("ERROR", e)
    for v in res["values"]:
        print("value", "; ".join(f"{k} = {fmt(x)}" for k, x in v["results"].items()), v["unit"])
    for c in res["checks"]:
        print("ok  " if c["pass"] else "FAIL", c["id"], fmt(c["value"]), "at most" if c["sense"] == "max" else "at least",
              fmt(c["limit"]), c["unit"], c["what"])
    if "--write" in argv:
        for path, text in files.items():
            with open(os.path.join(folder, path), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
    return 1 if res["errors"] or not all(c["pass"] for c in res["checks"]) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
