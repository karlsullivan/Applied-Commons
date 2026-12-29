# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared with Applied Commons orchestrator/app/packdata.py. Standard library only."""
import csv
import datetime
import hashlib
import io
import json
import math
import re
from decimal import Decimal
from pathlib import Path

VERSION = "ac-engineering-data/1"
BUILD = "construction/instructions.md"
PREVIOUS_ASSEMBLY = "ac-assembly/1"
ASSEMBLY = "ac-assembly/2"
BUILD_TEMPLATE = """# Assembly

## Skills needed

List the demonstrated skills and qualifications needed.

## Before you start

Time: Estimate or measurement, crew size and waiting time
Assistance: Steps and tasks needing help
Preparation: Workspace, hazards and controls

## Steps

1. **Action** Instructions and precautions.
   Tools: Equipment and setup for this step
   Details: Part | Dimensions and tolerances | Fasteners
   Drawing: Describe the added parts and viewing direction
   Check: What to measure and the acceptance limit
   If outside limits: Corrective action before continuing
"""


def planning(text):
    section = text.replace("\r", "").partition("## Before you start\n")[2].split("\n## ", 1)[0]
    return dict(re.findall(r"^(Time|Assistance|Preparation):[ \t]+(.+)$", section, re.M))


def assembly_steps(text, version=ASSEMBLY):
    """Read the build stage without guessing figures or engineering values."""
    headings = re.findall(r"^## (.+)$", text.replace("\r", ""), re.M)
    required = ["Skills needed", "Before you start", "Steps"]
    if [h for h in headings if h in required] != required:
        return [], ["Expected ## Skills needed, ## Before you start and ## Steps in order"]
    text = text.replace("\r", "")
    fields = ["Details", "Drawing", "Check"]
    rows, errors = [], []
    if version == ASSEMBLY:
        fields = ["Tools", *fields, "If outside limits"]
        skills = text.partition("## Skills needed\n")[2].split("\n## ", 1)[0].strip()
        if not skills or skills in BUILD_TEMPLATE.splitlines() or skills.lower() in {"tbd", "todo", "-"}:
            errors.append("Specify the skills needed for this design")
        plan = planning(text)
        for key in ("Time", "Assistance", "Preparation"):
            value = plan.get(key, "").strip()
            if (not value or f"{key}: {value}" in BUILD_TEMPLATE.splitlines()
                    or value.lower() in {"tbd", "todo", "-"}):
                errors.append(f"Before you start needs design-specific {key}")
    elif version != PREVIOUS_ASSEMBLY:
        return [], [f"Unsupported assembly format {version}"]
    body = re.split(r"(?m)^## ", text.split("## Steps\n", 1)[-1])[0].strip()
    groups = re.split(r"(?m)^(\d+)\. ", body)
    if groups[0] or len(groups) < 3 or "\n\n" in body:
        return [], ["Use one consecutive numbered list under ## Steps"]
    for n, (number, block) in enumerate(zip(groups[1::2], groups[2::2]), 1):
        lines = block.rstrip().splitlines()
        if (number != str(n) or len(lines) != len(fields)+1 or not re.fullmatch(
                r"\*\*[^*]+\*\* .+", lines[0]) or lines[0].startswith("**Action** Instructions and precautions.")):
            errors.append(f"Step {n} needs a bold action, instructions and these indented fields in order: "
                          + ", ".join(fields))
            continue
        row = {}
        for label, line in zip(fields, lines[1:]):
            prefix = "   " + label + ": "
            value = line[len(prefix):].strip()
            if (not line.startswith(prefix) or not value or line.rstrip() in BUILD_TEMPLATE.splitlines()
                    or (version == ASSEMBLY and (value.lower() in {"tbd", "todo", "unknown", "n/a", "-"}
                        or (label == "Details" and any(not item.strip() for item in value.split("|")))))):
                errors.append(f"Step {n} needs {label} with design-specific content")
            row[{"Drawing": "caption", "If outside limits": "correction"}.get(label, label.lower())] = value
        rows.append(row)
    return rows, errors
BOM = "materials/bom.csv"
PRICES = "materials/prices.csv"
CUT = "materials/cut-list.csv"
STOCK = "materials/stock-plan.csv"
TOOLS = "materials/tools.csv"
TESTS = "commissioning/test-record.csv"
PARAMS = "design/parameters.json"
# Ordered fields. A trailing ? permits an empty cell, never an omitted column.
FIELDS = {
    BOM: "line item parts? description qty_required unit_required purchase_qty? purchase_unit? "
         "unit_price_eur? line_total_eur? vat? price_date? supplier? make_buy_reuse notes?",
    CUT: "part name material qty length_mm? width_mm? thickness_mm? stock_mm? per_stock_piece? notes?",
    STOCK: "stock board stock_length_mm cuts used_mm end_trim_mm? offcut_mm",
    TOOLS: "tool purpose essential alternative? note?",
    PRICES: "item description purchase_unit unit_price_eur? vat? price_date? supplier? source? "
            "stock_at_check? region? match? note?",
    TESTS: "test date? tester? revision as_built_changes? measured? predicted_or_limit? result? notes?",
}
HEADERS = {path: spec.replace("?", "").split() for path, spec in FIELDS.items()}
CHOICES = {"match": ("specified", "substitute", "unconfirmed"),
           "essential": ("yes", "no"), "make_buy_reuse": ("make", "buy", "reuse"),
           "result": ("pass", "fail", "not done")}
POSITIVE = {"qty_required", "purchase_qty", "length_mm", "width_mm", "thickness_mm", "stock_mm", "stock_length_mm"}
COUNTS = {"line", "qty", "per_stock_piece"}
NONNEGATIVE = {"unit_price_eur", "line_total_eur", "used_mm", "end_trim_mm", "offcut_mm"}


def instructions(paths):
    if BUILD in paths:
        return ("Use the assembly template verbatim for headings, indentation and field order. "
                "Replace all examples. Give skills, time basis, assistance and preparation. "
                "State when time or help is unknown. Never infer a safe solo build. "
                "Write one action per step with five indented lines. Name tools from materials/tools.csv, "
                "part codes, applicable dimensions, tolerances and fixings, an observable check and "
                "what to do if it fails. Keep steps consecutive with "
                "no blank lines. Drawing specifies the view and added parts for the illustrator. "
                "Use consistent viewpoints and orange highlights. Do not claim artwork exists.\n")
    tables = [p for p in paths if p in FIELDS]
    if not tables:
        return ""
    lines = [VERSION + ". Use these exact CSV headers in order. Only listed nullable fields may be blank. "
             "Leave unknown values blank, never write unknown or invent zeros. Use ISO YYYY-MM-DD dates, "
             "decimal EUR, mm for dimensions, explicit units for quantities. Use a header alone for no cuts "
             "or stock. Explain unpriced items in note. Priced items need supplier, source, date, VAT, "
             "region and match. Keep BOM item codes unique and identical across both files."]
    for path in tables:
        fields = HEADERS[path]
        nullable = [k[:-1] for k in FIELDS[path].split() if k.endswith("?")]
        lines += [path, ",".join(fields), "Nullable: " + ", ".join(nullable)]
        for kind, keys in (("positive integer", COUNTS), ("positive decimal", POSITIVE),
                           ("nonnegative decimal", NONNEGATIVE)):
            if keys.intersection(fields):
                lines.append(kind + ": " + ", ".join(sorted(keys.intersection(fields))))
        for key in fields:
            if key in CHOICES:
                lines.append(key + ": " + "/".join(CHOICES[key]))
    return "\n".join(lines) + "\n"


def templates(paths):
    return {p: BUILD_TEMPLATE if p == BUILD else ",".join(HEADERS[p]) + "\n"
            for p in paths if p in HEADERS or p == BUILD}


def cell_error(key, value):
    if value.lower() in {"unknown", "null", "n/a", "?"}:
        return "use an empty optional cell or supply a value"
    if key in CHOICES and value not in CHOICES[key]:
        return "expected " + "/".join(CHOICES[key])
    if key in COUNTS and not re.fullmatch(r"[1-9][0-9]*", value):
        return "expected positive integer"
    if key in POSITIVE | NONNEGATIVE:
        if not re.fullmatch(r"[0-9]+(?:[.][0-9]+)?", value) or not math.isfinite(float(value)):
            return "expected finite nonnegative decimal"
        if key in POSITIVE and Decimal(value) == 0:
            return "expected positive decimal"
    if key in {"date", "price_date"}:
        try:
            if datetime.date.fromisoformat(value).isoformat() != value:
                return "expected YYYY-MM-DD"
        except ValueError:
            return "expected YYYY-MM-DD"
    return ""


def table(path, text):
    """Return parsed rows and actionable errors, including malformed quoting."""
    expected = HEADERS[path]
    rows, errors, seen = [], [], set()
    try:
        reader = csv.reader(io.StringIO(text), strict=True)
        if next(reader, None) != expected:
            return [], [f"{path}: columns must be {','.join(expected)}"]
        required = {k for k in FIELDS[path].split() if not k.endswith("?")}
        for cells in reader:
            if not cells:
                continue
            where = f"{path}:{reader.line_num}"
            if len(cells) != len(expected):
                errors.append(f"{where}: expected {len(expected)} fields, got {len(cells)}")
                continue
            row = dict(zip(expected, (c.strip() for c in cells)))
            rows.append(row)
            for key, value in row.items():
                problem = cell_error(key, value) if value else ("required" if key in required else "")
                if problem:
                    errors.append(f"{where} {key}: {problem}")
            if path in (BOM, PRICES):
                if row["item"] in seen:
                    errors.append(f"{where}: duplicate item {row['item']}")
                seen.add(row["item"])
            if path == BOM:
                if bool(row["purchase_qty"]) != bool(row["purchase_unit"]):
                    errors.append(f"{where}: purchase quantity and unit must appear together")
                if row["make_buy_reuse"] == "buy" and not row["purchase_qty"]:
                    errors.append(f"{where}: a purchase needs quantity and unit")
                if bool(row["unit_price_eur"]) != bool(row["line_total_eur"]):
                    errors.append(f"{where}: unit price and total must appear together")
            if path == PRICES:
                needed = ("supplier", "source", "price_date", "vat", "region", "match") if row["unit_price_eur"] else ("note",)
                for key in needed:
                    if not row[key]:
                        errors.append(f"{where}: missing {key}")
            if path == TESTS and row["result"] in ("pass", "fail") and not all(row[k] for k in ("tester", "date", "measured")):
                errors.append(f"{where}: results require tester, date and measurement")
    except csv.Error as exc:
        errors.append(f"{path}:{reader.line_num}: {exc}")
    if not rows and path not in (CUT, STOCK):
        errors.append(f"{path}: no data rows")
    return rows, errors


def parameter_errors(params):
    if not isinstance(params, dict) or not params:
        return [f"{PARAMS}: expected a nonempty parameter object"]
    errors, seen = [], set()
    pending = list(params.items())
    while pending and len(errors) < 20:
        key, spec = pending.pop()
        if isinstance(spec, dict) and spec and "value" not in spec:
            pending.extend((f"{key}.{name}", child) for name, child in spec.items())
            continue
        if key in seen or not key.strip():
            errors.append(f"{PARAMS}: empty or ambiguous parameter name {key!r}")
        seen.add(key)
        if not isinstance(spec, dict) or not all(
                isinstance(spec.get(k), str) and spec[k].strip() for k in ("unit", "source")):
            errors.append(f"{PARAMS}: {key} needs a unit and source")
            continue
        value = spec.get("value")
        if (not isinstance(value, (int, float, str, bool))
                or (isinstance(value, float) and not math.isfinite(value))
                or (isinstance(value, str) and not value.strip())):
            errors.append(f"{PARAMS}: {key} needs a finite scalar value")
    return errors


def validate(files, *, stage=None, earlier=None, revision=None):
    errors, parsed = [], {}
    if PARAMS in files:
        try:
            params = json.loads(files[PARAMS])
        except ValueError:
            return [f"{PARAMS}: invalid JSON"]
        errors.extend(parameter_errors(params))
    for path in HEADERS:
        if path in files:
            parsed[path], issues = table(path, files[path])
            errors.extend(issues)
    if stage in ("materials", "costs", "build"):
        required = {"materials": (BOM, TOOLS, CUT, STOCK), "costs": (BOM, PRICES), "build": (TESTS,)}
        errors.extend(f"{p}: missing file" for p in required[stage] if p not in files)
    if errors:
        return errors[:20]
    for row in parsed.get(TESTS, []):
        if revision and row["revision"] != revision:
            errors.append(f"{TESTS}: wrong revision for {row['test']}")
        if stage == "build" and row["result"]:
            errors.append(f"{TESTS}: leave results empty before testing")
    bom = {r["item"]: r for r in parsed.get(BOM, [])}
    if stage == "materials" and any(r["unit_price_eur"] or r["line_total_eur"] for r in bom.values()):
        errors.append(f"{BOM}: leave prices empty until costs")
    if PRICES in parsed:
        prices = {r["item"]: r for r in parsed[PRICES]}
        if prices.keys() != bom.keys():
            errors.append(f"{PRICES}: item codes must match the BOM")
        for item in sorted(prices.keys() & bom.keys()):
            a, b = bom[item], prices[item]
            if a["purchase_unit"] and a["purchase_unit"] != b["purchase_unit"]:
                errors.append(f"{PRICES}: purchase unit differs for {item}")
            if any(a[k] != b[k] for k in ("vat", "price_date", "supplier")):
                errors.append(f"{PRICES}: VAT, date or supplier differs for {item}")
            if (Decimal(a["unit_price_eur"] or "-1") != Decimal(b["unit_price_eur"] or "-1")
                    or bool(a["line_total_eur"]) != bool(a["unit_price_eur"])):
                errors.append(f"{PRICES}: inconsistent price for {item}")
    if stage == "costs" and earlier and BOM in earlier:
        old, issues = table(BOM, earlier[BOM])
        errors.extend(issues)
        def fixed(rows):
            return [{k: v for k, v in r.items() if k not in
                     ("unit_price_eur", "line_total_eur", "vat", "price_date", "supplier")} for r in rows]
        if not issues and fixed(old) != fixed(parsed[BOM]):
            errors.append(f"{BOM}: costs changed non-price fields")
    return errors[:20]


def dimensions(variant):
    """Overall assembled dimensions, in millimetres. Omit all three if unknown."""
    keys = ("length", "width", "height")
    if not isinstance(variant, dict):
        return ["variant must be an object"]
    if any(k in variant for k in keys):
        for key in keys:
            value = variant.get(key)
            if type(value) not in (float, int) or not 0 < value < math.inf:
                return ["variant needs positive numeric length, width and height in mm"]
    return []


def fingerprint(files, variant):
    # Commissioning records already had a fixed header. Validate them directly
    # so recording a physical test does not invalidate an older materials layout.
    data = {k: files[k].replace("\r\n", "\n") for k in (*HEADERS, PARAMS) if k != TESTS and k in files}
    return hashlib.sha256(json.dumps([data, variant], sort_keys=True).encode()).hexdigest()


def folder_errors(root, unit, folder, manifest):
    path = Path(root) / "legacy-data.json"
    legacy = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    files = {k: (Path(folder) / k).read_text(encoding="utf-8") for k in (*HEADERS, PARAMS)
             if (Path(folder) / k).is_file()}
    if "assembly_format" in manifest:
        for path in [Path(folder) / BUILD, *(Path(folder) / "construction/figures").glob("step-*.svg")]:
            if path.is_file():
                files[path.relative_to(folder).as_posix()] = path.read_text(encoding="utf-8")
    return revision_errors(unit, manifest, files, legacy)


def revision_errors(unit, manifest, files, legacy):
    """Legacy exceptions cover only unchanged data in the original revision."""
    version = manifest.get("engineering_data")
    variant = manifest.get("variant", {})
    if not version and legacy.get(unit) == fingerprint(files, variant):
        return validate({TESTS: files[TESTS]}, revision=unit.split("/")[-1]) if TESTS in files else []
    if version != VERSION:
        return [f"{unit}: engineering_data must be {VERSION}"]
    errors = dimensions(variant) + validate(files, revision=unit.split("/")[-1])
    if "assembly_format" in manifest:
        rows, problems = assembly_steps(files.get(BUILD, ""), manifest["assembly_format"])
        errors.extend(problems)
        released = manifest.get("status", {}).get("build_ready")
        if released or manifest["assembly_format"] == ASSEMBLY:
            from xml.etree import ElementTree
            for n in range(1, len(rows) + 1):
                if not released and f"construction/figures/step-{n}.svg" not in files:
                    continue
                try:
                    svg = ElementTree.fromstring(files[f"construction/figures/step-{n}.svg"])
                    title = svg.findtext("{http://www.w3.org/2000/svg}title") or ""
                    if not title.startswith(f"Step {n}: ") or not title.partition(":")[2].strip():
                        errors.append(f"Step {n} drawing title does not match")
                    if manifest["assembly_format"] == ASSEMBLY and (
                            svg.tag != "{http://www.w3.org/2000/svg}svg" or not any(
                                node.tag.rsplit("}", 1)[-1] in {"path", "rect", "line", "polyline", "polygon",
                                                              "circle", "ellipse", "use", "image"}
                                for node in svg.iter())):
                        errors.append(f"Step {n} needs an SVG with drawing elements")
                except (KeyError, ElementTree.ParseError, ValueError):
                    errors.append(f"Step {n} drawing missing or invalid")
    for path, key in ((BOM, "bom"), (TOOLS, "tooling"), (CUT, "cut_list"), (STOCK, "stock_plan"),
                      (PRICES, "costs"), (TESTS, "commissioning")):
        declaration = manifest.get("deliverables", {}).get(key)
        if isinstance(declaration, (list, str)) and path not in (
                declaration if isinstance(declaration, list) else [declaration]):
            errors.append(f"{key}: expected path {path}")
        if path not in files and not (isinstance(declaration, dict) and (
                (declaration.get("missing") and not manifest.get("status", {}).get("build_ready"))
                or (declaration.get("applicable") is False and declaration.get("rationale")))):
            errors.append(f"{path}: missing file or explicit declaration")
    if manifest.get("status", {}).get("build_ready") and PARAMS not in files:
        errors.append(f"{PARAMS}: missing design parameters")
    return errors
