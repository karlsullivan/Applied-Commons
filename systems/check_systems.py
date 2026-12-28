# SPDX-License-Identifier: GPL-3.0-or-later
"""Check the productive systems in systems/<code>/system.json.

    python3 systems/check_systems.py                 files, packs and figures only
    python3 systems/check_systems.py --api URL       also resolve graph codes live
    python3 systems/check_systems.py --graph FILE    ... or against a graph export

A productive system (controlling instruction section 16) is a composition of
capabilities, technologies and designs, written as the process chain of
retained section 10. Checks: the fields are there; every process carries the
ten section 10 headings; every quantity has a value state from the graph's
scale and the basis or source that state needs; material, source and pack
references resolve; each product's timber figures match its pack's stock plan;
an establishment sequence's stages are numbered in order, each with its
equipment, a costed quantity and what it enables;
with a graph, every capability and technology code is a live record.
Exit status 1 when anything fails."""
import argparse
import csv
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORMAT = "ac-productive-system/1"
STATES = ("evidenced", "calculated", "estimated", "assumed", "unknown", "n/a")
SECTION10 = ("equipment", "material", "labour", "energy", "capacity", "yield", "quality",
             "economics", "alternatives", "safety")
QUANTITIES = ("labour", "energy", "capacity", "yield", "economics")
TOP = ("format", "code", "revision", "date", "title", "status", "summary", "boundary", "map",
       "materials", "balance", "processes", "products", "connections", "dependencies", "open",
       "sources")
DEP_KINDS = ("raw material", "manufactured component", "equipment", "energy", "consumable",
             "replacement part", "skill", "external service", "regulatory", "supply chain")
ROUTES = ("local", "recovered", "repaired", "substituted", "regional", "purchased", "reduced")
#: Sawn stock items in a pack's stock plan: T45x95, TT95x95, TT95 (square), T45x95T.
SAWN = re.compile(r"^TT?(\d+)(?:x(\d+))?T?$")


def pack_timber(root: Path, pack: str, revision: str) -> dict:
    """The sawn timber a pack revision buys and uses, from its stock plan:
    bought volume (m3, every stock length bought), the pressure-treated part
    of it (TT... and ...T items) and the fraction the cut list uses. Sheet
    stock (plywood) is not sawn timber and is left out."""
    plan = root / "packs" / pack / revision / "materials" / "stock-plan.csv"
    bought = used = treated = 0.0
    with open(plan, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            m = SAWN.match(row["stock"])
            if not m:
                continue
            a, b = int(m.group(1)), int(m.group(2) or m.group(1))
            volume = a * b / 1e6 * float(row["stock_length_mm"]) / 1000
            bought += volume
            used += a * b / 1e6 * float(row["used_mm"]) / 1000
            if row["stock"].startswith("TT") or row["stock"].endswith("T"):
                treated += volume
    if not bought:
        raise ValueError(f"{plan}: no sawn timber rows")
    return {"sawn_m3": round(bought, 3), "treated_m3": round(treated, 3),
            "used_fraction": round(used / bought, 3)}


def _quantity(where: str, q, sources: set) -> list[str]:
    if isinstance(q, list) and q:
        return [p for i, item in enumerate(q) for p in _quantity(f"{where} [{i + 1}]", item, sources)]
    if not isinstance(q, dict) or "state" not in q:
        return [f"{where}: a quantity needs a value state"]
    out = []
    state = q["state"]
    if state not in STATES:
        out.append(f"{where}: state {state!r} is not one of {', '.join(STATES)}")
    if state in ("evidenced", "calculated", "estimated", "assumed") and not q.get("basis"):
        out.append(f"{where}: a {state} value needs its basis")
    if state in ("evidenced", "calculated", "estimated", "assumed") and q.get("value") in (None, ""):
        out.append(f"{where}: a {state} quantity needs a value")
    if state == "evidenced" and not q.get("source"):
        out.append(f"{where}: an evidenced value needs a source")
    for s in _list(q.get("source")):
        if s not in sources:
            out.append(f"{where}: source {s!r} is not in sources")
    return out


def _list(v) -> list:
    return v if isinstance(v, list) else ([] if v in (None, "") else [v])


def check(system: dict, root: Path = ROOT, graph: dict | None = None) -> list[str]:
    """Everything wrong with one system, as readable lines (empty when it passes)."""
    out = [f"missing field {k}" for k in TOP if k not in system]
    if out:
        return out
    if system["format"] != FORMAT:
        out.append(f"format is {system['format']!r}, not {FORMAT}")
    sources = {s.get("key") for s in system["sources"]}
    for s in system["sources"]:
        if not s.get("key") or not s.get("title") or not (s.get("url") or s.get("held")):
            out.append(f"source {s.get('key')!r}: needs a key, a title and a url (or where it is held)")
    materials = {m.get("key") for m in system["materials"]}
    caps, techs = set(), set()

    for row in system["balance"]["rows"]:
        if row.get("material") and row["material"] not in materials:
            out.append(f"balance row {row.get('stage')!r}: material {row['material']!r} is not listed")
    out += _quantity("balance", {**system["balance"], "value": "table"}, sources)

    keys = set()
    for p in system["processes"]:
        k = p.get("key")
        where = f"process {k}"
        if k in keys:
            out.append(f"{where}: key used twice")
        keys.add(k)
        for field in ("name", "capabilities", "inputs", "outputs"):
            if not p.get(field):
                out.append(f"{where}: needs {field}")
        for field in SECTION10:
            if field not in p:
                out.append(f"{where}: missing section 10 heading {field}")
        for field in QUANTITIES:
            if field in p:
                out += _quantity(f"{where} {field}", p[field], sources)
        for m in p.get("inputs", []) + p.get("outputs", []) + p.get("coproducts", []):
            if m not in materials:
                out.append(f"{where}: material {m!r} is not listed")
        caps.update(p.get("capabilities") or [])
        techs.update(p.get("technologies") or [])
        for d in p.get("packs") or []:
            if not (root / "packs" / d["pack"] / d["revision"] / "manifest.json").is_file():
                out.append(f"{where}: pack {d['pack']} revision {d['revision']} not found")
        for s in _list(p.get("sources")):
            if s not in sources:
                out.append(f"{where}: source {s!r} is not in sources")

    # The establishment sequence, where a system has one: stages in order,
    # each with its equipment, designs, cost and what it newly enables.
    stages = system.get("stages")
    if stages is not None and not isinstance(stages, list):
        out.append("stages: a list of stages")
        stages = []
    for i, st in enumerate(stages or [], 1):
        where = f"stage {st.get('stage')}"
        if st.get("stage") != i:
            out.append(f"{where}: stages are numbered 1, 2, 3 ... in order (expected {i})")
        for field in ("name", "equipment", "enables"):
            if not st.get(field):
                out.append(f"{where}: needs {field}")
        if "cost" not in st:
            out.append(f"{where}: needs cost")
        else:
            out += _quantity(f"{where} cost", st["cost"], sources)
        techs.update(st.get("technologies") or [])
        for d in st.get("packs") or []:
            if not (root / "packs" / d["pack"] / d["revision"] / "manifest.json").is_file():
                out.append(f"{where}: pack {d['pack']} revision {d['revision']} not found")
        for s in _list(st.get("sources")):
            if s not in sources:
                out.append(f"{where}: source {s!r} is not in sources")

    finished = next((r["percent"] for r in system["balance"]["rows"]
                     if r.get("material") == system["balance"].get("finished")), None)
    if not finished:
        out.append("balance: the finished-stock row named by balance.finished is missing")
    for prod in system["products"]:
        where = f"product {prod.get('pack')} {prod.get('revision')}"
        try:
            got = pack_timber(root, prod["pack"], prod["revision"])
        except (OSError, KeyError, ValueError) as exc:
            out.append(f"{where}: {exc}")
            continue
        for field in ("sawn_m3", "treated_m3", "used_fraction"):
            if prod.get(field) != got[field]:
                out.append(f"{where}: {field} {prod.get(field)} but the stock plan gives {got[field]}")
        if finished:
            want = round(got["sawn_m3"] * 100 / finished, 3)
            if prod.get("log_m3") != want:
                out.append(f"{where}: log_m3 {prod.get('log_m3')} but sawn_m3 x 100 / {finished} = {want}")
    # A process value stated as the range of a product figure must match it.
    fractions = [p.get("used_fraction") for p in system["products"] if p.get("used_fraction") is not None]
    for p in system["processes"]:
        for field in QUANTITIES:
            for q in (p.get(field) if isinstance(p.get(field), list) else [p.get(field)]):
                if isinstance(q, dict) and q.get("derived") == "products.used_fraction":
                    want = (f"{round(100 * min(fractions))} to {round(100 * max(fractions))}"
                            if fractions else None)
                    if q.get("value") != want:
                        out.append(f"process {p.get('key')} {field}: {q.get('value')!r} but the products give {want!r}")

    for c in system["connections"]:
        where = f"connection {c.get('from')} -> {c.get('use')}"
        for m in _list(c.get("from")):
            if m not in materials:
                out.append(f"{where}: material {m!r} is not listed")
        if not c.get("conditions"):
            out.append(f"{where}: needs the conditions it holds under")
        out += _quantity(where, c.get("support"), sources)
        caps.update(_list(c.get("capability")))
        for d in c.get("packs") or []:
            if not (root / "packs" / d["pack"] / d["revision"] / "manifest.json").is_file():
                out.append(f"{where}: pack {d['pack']} revision {d['revision']} not found")

    for m in system.get("monitoring") or []:
        if not m.get("measure") or not m.get("keep"):
            out.append(f"monitoring {m.get('measure')!r}: needs a measure and the range to keep")
        for k in _list(m.get("source")):
            if k not in sources:
                out.append(f"monitoring {m.get('measure')!r}: source {k!r} is not in sources")

    for d in system["dependencies"]:
        if d.get("kind") not in DEP_KINDS:
            out.append(f"dependency {d.get('item')!r}: kind {d.get('kind')!r} is not one of the section 15 kinds")
        for r in _list(d.get("routes")):
            if r not in ROUTES:
                out.append(f"dependency {d.get('item')!r}: route {r!r} is not one of {', '.join(ROUTES)}")

    if graph is not None:
        live_caps = {c["code"]: c for c in graph.get("capabilities") or []}
        live_impl = {i["code"]: i for i in graph.get("implementations") or []}
        maps = {n["code"] for n in graph.get("needs") or []}
        if system["map"] not in maps:
            out.append(f"map {system['map']!r} is not a live capability map")
        for c in sorted(caps):
            if (live_caps.get(c) or {}).get("status") in (None, "rejected"):
                out.append(f"capability {c!r} is not a live record")
        for t in sorted(techs):
            i = live_impl.get(t)
            if not i or i.get("status") == "rejected" or i.get("technology"):
                out.append(f"technology {t!r} is not a live technology record")
    return out


def load(root: Path = ROOT) -> list[tuple[Path, dict]]:
    return [(p, json.loads(p.read_text(encoding="utf-8")))
            for p in sorted((root / "systems").glob("*/system.json"))]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--api")
    ap.add_argument("--graph")
    args = ap.parse_args(argv)
    graph = None
    if args.api:
        with urllib.request.urlopen(args.api.rstrip("/") + "/graph/export?candidates=true", timeout=60) as r:
            graph = json.load(r)
    elif args.graph:
        graph = json.loads(Path(args.graph).read_text(encoding="utf-8"))
    failed = 0
    systems = load()
    for path, system in systems:
        problems = check(system, graph=graph)
        if path.parent.name != system.get("code"):
            problems.insert(0, f"folder {path.parent.name} but code {system.get('code')!r}")
        failed += bool(problems)
        print(("FAIL " if problems else "ok   ") + path.parent.name)
        for p in problems:
            print("     - " + p)
    print(f"{'FAIL' if failed else 'PASS'}: {len(systems)} system(s), {failed} failing"
          + ("" if graph is not None else "; graph codes not checked"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
