"""Closeout phase 7: apply the capability disposition register (register.md,
AC 47151dd), approved by the maintainer as one batch on 2026-12-18.

    apply.py API OUT [--apply]     plan from the live graph; --apply posts it
    apply.py --rollback OUT API    restore what OUT/pre.json and OUT/done.json record

Approved records that change are reopened, updated through one graph update
and approved again. Safety-critical and medical records the API will not
approve without a review of the new revision stay candidates for their graph
review. Retired capabilities are rejected with a "Superseded" note saying
where their content went; edges and library links are moved or rejected,
never deleted."""
import importlib.util
import json
import os
import re
import sys
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decisions as dc  # noqa: E402
import register  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "cc", os.path.join(HERE, "..", "2026-12-14-capability-approval", "capcorrect.py"))
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
call = cc.call

DAY = dc.DAY
WHY = dc.WHY
BY = "maintainer (phase 7 register approved 2026-12-18; applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), closeout phase 7 2026-12-18"
# The register the maintainer approved: a fresh plan must give the same.
EXPECT = {"retiring": 60, "new": 18, "moves": 76, "deps_reject": 100, "deps_new": 29,
          "lib_moves": 13, "add": 63, "raise": 4, "reject": 4}


def bare(x):
    if isinstance(x, dict):
        x = {k: bare(y) for k, y in x.items()}
        return {k: y for k, y in x.items() if y not in (None, {}, [], "")}
    return [bare(y) for y in x] if isinstance(x, list) else x


def plain(text):
    return re.sub(r"[^a-z0-9]+", " ", str(text or "").lower()).strip()


def clip(text, n=2000):
    return text if len(text) <= n else text[:n - 1] + "…"


def try_call(api, method, path, body):
    try:
        return call(api, method, path, body), None
    except urllib.error.HTTPError as e:
        return None, f"{e.code} {e.read().decode()[:300]}"


# ---------------------------------------------------------------- records
def cap_rows(g, p, problems):
    caps = {c["code"]: c for c in g["capabilities"]}
    rows, changed = [], []
    for code, d in dc.D.items():
        if code in p["retiring"]:
            continue
        sc = code in p["sc_inherit"]
        keys = [k for k in ("name", "description", "routes_minus", "routes_plus", "routes_link") if k in d]
        if not keys and not sc:
            continue
        rec = cc.cap_record(caps[code])
        if "name" in d:
            rec["name"] = d["name"]
        if "description" in d:
            rec["description"] = d["description"]
        names = [r["name"] for r in rec["routes"]]
        for n in d.get("routes_minus", []):
            if n not in names:
                problems.append(f"{code}: no route {n!r}")
            rec["routes"] = [r for r in rec["routes"] if r["name"] != n]
        for r in d.get("routes_plus", []):
            if r["name"] not in names:
                rec["routes"].append(dict(r))
        for n, impl in d.get("routes_link", {}).items():
            hit = [r for r in rec["routes"] if r["name"] == n]
            if not hit:
                problems.append(f"{code}: no route {n!r} to link")
            for r in hit:
                r["implementation"] = impl
        if sc:
            rec["safety_critical"] = True
        if len(rec["routes"]) > 12:
            problems.append(f"{code}: {len(rec['routes'])} routes (API limit 12)")
        rows.append(rec)
        changed.append(code)
    for code, n in dc.NEW.items():
        rec = cc.new_cap(code, n["name"], n["description"], n["purpose"], n["failure_modes"],
                         n["safety_critical"] or code in p["sc_inherit"])
        rec["routes"] = [dict(r) for r in n["routes"]]
        rec["produces"] = list(n["produces"])
        rows.append(rec)
    # The API's own name rules (graph._misfiled_capability).
    live = {c["code"]: plain(c["name"]) for c in g["capabilities"] if c["code"] not in p["retiring"]}
    for rec in rows:
        live[rec["code"]] = plain(rec["name"])
    for rec in rows:
        name = rec["name"]
        if re.match(r"(?i)^(obtain|buy|purchase|procure|acquire)\b", name) or re.search(r"[A-Z]", name[1:]):
            problems.append(f"{rec['code']}: name {name!r} breaks the API's naming rule")
        same = [c for c, pl in live.items() if c != rec["code"] and pl == live[rec["code"]]]
        if same:
            problems.append(f"{rec['code']}: name {name!r} is also {same}")
    return rows, changed


def impl_rows(g, p, source_keys):
    impls = {i["code"]: i for i in g["implementations"]}
    rows = []
    for code, t in dc.NEW_TECH.items():
        rows.append({"code": code, "capability": t["capability"], "name": t["name"],
                     "pathway": t["pathway"], "description": t["description"], "kind": "technology",
                     "licence_class": "unknown"})
    for m in sorted(p["moves"], key=lambda m: (m["kind"] != "technology", m["code"])):
        i = impls[m["code"]]
        rec = cc.impl_record(i, source_keys)
        rec["capability"] = m["to"]
        rec["kind"] = i["kind"]
        rec["parent"] = i.get("parent")
        rows.append(rec)
    return rows


def changed_maps(g, p):
    needs = {n["map"]["key"]: n for n in g["needs"] if (n.get("map") or {}).get("nodes")}
    return [k for k in sorted(needs)
            if p["need_fields"].get(k) or bare(p["maps_after"][k]) != bare(needs[k]["map"])]


def need_rows(g, p, keys):
    cats = {c["id"]: c["name"] for c in g["categories"]}
    needs = {n["map"]["key"]: n for n in g["needs"] if (n.get("map") or {}).get("nodes")}
    rows = []
    for k in keys:
        row = cc.need_row(needs[k], cats, p["maps_after"][k])
        row.update(p["need_fields"].get(k) or {})
        rows.append(row)
    return rows


def dep_rows(p):
    return [{k: d.get(k) for k in cc.DEP_FIELDS} for d in p["deps_out"] + p["deps_new"]]


def link_rows(g, p):
    by = {(l["capability"], l["category"], l.get("need")): l for l in g["links"]}
    rows = []
    for c, cat, need, rel in p["link_ops"]["add"]:
        note = (f"Map placement ({WHY}, {DAY})." if need else f"Technical domain ({WHY}, {DAY}).")
        rows.append({"capability": c, "category": cat, "need": need, "relevance": rel, "note": note,
                     "state": "INFERRED"})
    for c, cat, need, rel in p["link_ops"]["raise"]:
        l = by[(c, cat, need)]
        rows.append({"capability": c, "category": cat, "need": need, "relevance": rel,
                     "note": ((l.get("note") or "") + f" Required by its map ({WHY}, {DAY}).").strip(),
                     "state": l.get("state") or "INFERRED", "source": l.get("source"),
                     "locator": l.get("locator") or ""})
    return rows


def superseded(code):
    d = dc.D[code]
    k = d["d"]
    if k == dc.MERGE:
        where = f"merged into {d['to'][0]}" + (f" (also {', '.join(d['also'])})" if d.get("also") else "")
    elif k == dc.SPLIT:
        where = "split into " + ", ".join(d["to"] + d.get("also", []))
    elif k == dc.TECH:
        where = (f"now the technology {code} under {d['to'][0]}" if code in dc.NEW_TECH
                 else f"a class of products; its technology moves to {d['to'][0]}")
    else:
        where = d["where"]
    return f"Superseded {DAY} ({WHY}): {where}. {d.get('why', '')}".strip()


def plan(g):
    counts = open(os.path.join(HERE, "counts.txt")).read()
    p = register.plan(g, counts)
    problems = list(p["problems"])
    got = {"retiring": len(p["retiring"]), "new": len(dc.NEW), "moves": len(p["moves"]),
           "deps_reject": len(p["deps_reject"]), "deps_new": len(p["deps_new"]),
           "lib_moves": len(p["lib_moves"]), **{k: len(v) for k, v in p["link_ops"].items()}}
    if got != EXPECT:
        problems.append(f"the graph has moved since the register: {got} != {EXPECT}")
    return p, problems


# ---------------------------------------------------------------- ids
def details(api, codes):
    ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    deps, links = {}, {}
    for code in sorted(codes):
        if code not in ids:
            continue
        d = call(api, "GET", f"/graph/capabilities/{ids[code]}")
        for e in d["requires"]:
            deps[(e["capability"], e["requires"])] = e
        for l in d["serves"]:
            links[(l["capability"], l["category"], l.get("need"))] = l
    return ids, deps, links


def record_keys(api, p, problems):
    """Library record id (CAP14) -> the external key of the record holding the
    link being moved (record ids repeat across library tables)."""
    by_link = {}

    def walk(x):
        if isinstance(x, dict):
            if "key" in x and "payload" in x:
                for l in x.get("links") or []:
                    by_link[l["id"]] = x["key"]
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)

    walk(call(api, "GET", "/library/export"))
    keys = {}
    for m in p["lib_moves"]:
        if m.get("id"):
            k = by_link.get(m["id"])
            if k is None or keys.get(m["record"], k) != k:
                problems.append(f"library link {m['id']} ({m['record']}): record key {k}")
            else:
                keys[m["record"]] = k
    for m in p["lib_moves"]:
        if m["record"] not in keys:
            problems.append(f"library record {m['record']}: no key")
    return keys


def touched(p):
    codes = set()
    for d in p["deps_reject"]:
        codes |= {d["edge"][0]}
    for d in p["deps_out"] + p["deps_new"]:
        codes.add(d["capability"])
    for op in p["link_ops"].values():
        codes |= {x[0] for x in op}
    return codes


# ---------------------------------------------------------------- apply
def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    p, problems = plan(g)
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    caps_rows, cap_changed = cap_rows(g, p, problems)
    lib_keys = record_keys(api, p, problems)
    impls = impl_rows(g, p, source_keys)
    maps = changed_maps(g, p)
    nrows = need_rows(g, p, maps)
    deps = dep_rows(p)
    links = link_rows(g, p)
    print(f"graph revision {g['graph_revision']} | capabilities changed {len(cap_changed)}, new "
          f"{len(dc.NEW)}, retired {len(p['retiring'])} | implementations {len(impls)} | maps "
          f"{len(maps)} | dependencies posted {len(deps)}, rejected {len(p['deps_reject'])} | links "
          f"posted {len(links)}, rejected {len(p['link_ops']['reject'])} | library {len(p['lib_moves'])}")
    payload = {"origin": "maintainer", "proposed_by": PROPOSER,
               "summary": f"{WHY}: disposition register approved {DAY}",
               "capabilities": caps_rows, "implementations": impls, "dependencies": deps,
               "links": links, "needs": nrows}
    json.dump(payload, open(os.path.join(out, "payload.json"), "w"), indent=1)
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    done = {"reopened": {"needs": [], "capabilities": [], "implementations": []}, "deps": [],
            "links": [], "library": [], "approved": [], "refused": [], "retired": []}

    def save():
        json.dump(done, open(os.path.join(out, "done.json"), "w"), indent=1)

    caps = {c["code"]: c for c in g["capabilities"]}
    imap = {i["code"]: i for i in g["implementations"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    needs = {n["map"]["key"]: n for n in g["needs"] if (n.get("map") or {}).get("nodes")}
    _, deps_before, links_before = details(api, touched(p))

    # 1. Reopen the approved records the update changes.
    for k in maps:
        n = needs[k]
        if n["status"] == "approved":
            call(api, "POST", f"/graph/needs/{need_ids[n['code']]}/decision",
                 {"decision": "candidate", "decided_by": BY,
                  "note": clip(f"Reopened {DAY} for the {WHY}." + cc.previous(n))})
            done["reopened"]["needs"].append(k)
    for code in cap_changed:
        c = caps[code]
        if c["status"] == "approved":
            call(api, "POST", f"/graph/capabilities/{c['id']}/decision",
                 {"decision": "candidate", "decided_by": BY,
                  "note": clip(f"Reopened {DAY}: changed under the {WHY}." + cc.previous(c))})
            done["reopened"]["capabilities"].append(code)
    for m in p["moves"]:
        i = imap[m["code"]]
        if i["status"] == "approved":
            call(api, "POST", f"/graph/implementations/{i['id']}/decision",
                 {"decision": "candidate", "decided_by": BY,
                  "note": clip(f"Reopened {DAY}: moves to {m['to']} under the {WHY}." + cc.previous(i))})
            done["reopened"]["implementations"].append(m["code"])
    save()

    # 2. One graph update.
    r = call(api, "POST", "/graph/updates", payload)
    done["update"] = r["update_id"]
    done["counts"], done["skipped"] = r["counts"], r["skipped"]
    save()
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    if r["skipped"]:
        print("STOPPED: the update skipped records; nothing decided. Roll back with --rollback.")
        return 3

    # 3. Edges: reject the old, make sure every posted one is active.
    ids, deps_now, links_now = details(api, touched(p))
    for d in p["deps_reject"]:
        a, b, kind = d["edge"]
        e = deps_now.get((a, b))
        if e is None or e["status"] != "active":
            problems.append(f"dependency {a} -> {b}: not active before rejection")
            continue
        call(api, "POST", f"/graph/dependencies/{e['id']}/decision",
             {"decision": "rejected", "decided_by": BY, "note": clip(f"{WHY} ({DAY}): {d['why']}")})
        done["deps"].append({"id": e["id"], "was": "active", "now": "rejected"})
    for d in deps:
        key = (d["capability"], d["requires"])
        e = deps_now.get(key)
        before = deps_before.get(key)
        if e is None:
            problems.append(f"dependency {key}: not stored")
            continue
        if before is None:
            done["deps"].append({"id": e["id"], "was": None, "now": "active"})
        if e["status"] != "active":
            call(api, "POST", f"/graph/dependencies/{e['id']}/decision",
                 {"decision": "approved", "decided_by": BY, "note": f"Restored by the {WHY} ({DAY})."})
            done["deps"].append({"id": e["id"], "was": "rejected", "now": "active"})
    for c, cat, need in p["link_ops"]["reject"]:
        l = links_now.get((c, cat, need))
        if l is None or l["status"] != "active":
            problems.append(f"link {c} -> {cat}/{need}: not active before rejection")
            continue
        call(api, "POST", f"/graph/links/{l['id']}/decision",
             {"decision": "rejected", "decided_by": BY,
              "note": f"Not in its technical domains after the {WHY} ({DAY})."})
        done["links"].append({"id": l["id"], "was": "active", "now": "rejected"})
    for row in links:
        key = (row["capability"], row["category"], row["need"])
        l, before = links_now.get(key), links_before.get(key)
        if l is None:
            problems.append(f"link {key}: not stored")
            continue
        if before is None:
            done["links"].append({"id": l["id"], "was": None, "now": "active"})
        elif before["relevance"] != l["relevance"]:
            done["links"].append({"id": l["id"], "relevance_was": before["relevance"], "key": list(key)})
        if l["status"] != "active":
            call(api, "POST", f"/graph/links/{l['id']}/decision",
                 {"decision": "approved", "decided_by": BY, "note": f"Restored by the {WHY} ({DAY})."})
            done["links"].append({"id": l["id"], "was": "rejected", "now": "active"})
    save()

    # 4. Library links.
    for m in p["lib_moves"]:
        if m["action"] == "move":
            row = call(api, "POST", "/library/links", {
                "record": lib_keys[m["record"]], "target_type": "capability", "target": m["to"],
                "basis": f"{m['capability']} superseded by {m['to']} ({WHY}, {DAY})",
                "status": m["status"], "note": f"Moved from {m['capability']} ({WHY}).",
                "decided_by": BY})
            done["library"].append({"id": row["id"], "was": None, "now": row["status"]})
        if m["action"] in ("move", "reject") and m.get("id"):
            call(api, "POST", f"/library/links/{m['id']}/decision",
                 {"status": "rejected", "decided_by": BY,
                  "note": m.get("note") or f"{m['capability']} superseded ({WHY}, {DAY})."})
            done["library"].append({"id": m["id"], "was": m["status"] or "confirmed", "now": "rejected"})
        if m["action"] == "confirm":
            row = call(api, "POST", "/library/links", {
                "record": lib_keys[m["record"]], "target_type": "capability", "target": m["capability"],
                "basis": m["note"], "status": "confirmed", "note": m["note"], "decided_by": BY})
            done["library"].append({"id": row["id"], "was": None, "now": row["status"]})
    save()

    # 5. Retire.
    for code in p["retiring"]:
        c = caps[code]
        call(api, "POST", f"/graph/capabilities/{c['id']}/decision",
             {"decision": "rejected", "decided_by": BY, "note": clip(superseded(code) + cc.previous(c))})
        done["retired"].append(code)
    save()

    # 6. Approve: capabilities, then implementations, then maps.
    ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    now = {c["code"]: c for c in call(api, "GET", "/graph/export?candidates=true")["capabilities"]}
    for code in sorted(set(p["active"])):
        c = now.get(code)
        if c is None or c["status"] != "candidate":
            continue
        before = caps.get(code)
        if code in dc.NEW:
            note = f"Approved {DAY} by the maintainer: new capability in the phase 7 register ({dc.NEW[code]['source']})."
        elif code in cap_changed and before["status"] == "approved":
            note = f"Approved again {DAY} by the maintainer with the phase 7 register." + cc.previous(before)
        else:
            note = f"Approved {DAY} by the maintainer with the phase 7 register." + cc.previous(before)
        _, err = try_call(api, "POST", f"/graph/capabilities/{ids[code]}/decision",
                          {"decision": "approved", "decided_by": BY, "note": clip(note)})
        (done["refused"] if err else done["approved"]).append(["capability", code] + ([err] if err else []))
    save()
    after = call(api, "GET", "/graph/export?candidates=true")
    inow = {i["code"]: i for i in after["implementations"]}
    for code in list(dc.NEW_TECH) + [m["code"] for m in p["moves"]]:
        i, before = inow[code], imap.get(code)
        if i["status"] != "candidate" or (before is not None and before["status"] != "approved"):
            continue
        body = {"decision": "approved", "decided_by": BY}
        if before is None:
            body["note"] = f"Approved {DAY} by the maintainer: technology in the phase 7 register."
        else:
            body["note"] = clip(f"Approved again {DAY}: content unchanged, moved to {i['capability']} "
                                f"with the phase 7 register." + cc.previous(before))
            if before.get("independent_check"):
                body["independent_check"] = before["independent_check"]
        _, err = try_call(api, "POST", f"/graph/implementations/{i['id']}/decision", body)
        (done["refused"] if err else done["approved"]).append(["implementation", code] + ([err] if err else []))
    for k in done["reopened"]["needs"]:
        n = needs[k]
        _, err = try_call(api, "POST", f"/graph/needs/{need_ids[n['code']]}/decision", {
            "decision": "approved", "decided_by": BY,
            "note": clip(f"Approved again {DAY} by the maintainer with the phase 7 register (update "
                         f"{r['update_id']}). Covers the capability architecture and acceptance framework "
                         "only, not its capabilities, technologies or designs." + cc.previous(n))})
        (done["refused"] if err else done["approved"]).append(["need", k] + ([err] if err else []))
    done["problems"] = problems
    save()
    after = call(api, "GET", "/graph/export?candidates=true")
    json.dump(after, open(os.path.join(out, "after.json"), "w"))
    print("revision", after["graph_revision"], "| export problems", after["problems"])
    print("approved", len(done["approved"]), "| left candidate (review or check needed):")
    for x in done["refused"]:
        print("  ", *x)
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
    return 0 if not problems else 3


# ---------------------------------------------------------------- rollback
def rollback(out, api):
    g = json.load(open(os.path.join(out, "pre.json")))
    done = json.load(open(os.path.join(out, "done.json")))
    by = BY + " (rollback)"
    p, _ = plan(g)
    caps = {c["code"]: c for c in g["capabilities"]}
    imap = {i["code"]: i for i in g["implementations"]}
    needs = {n["map"]["key"]: n for n in g["needs"] if (n.get("map") or {}).get("nodes")}
    cats = {c["id"]: c["name"] for c in g["categories"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    now = call(api, "GET", "/graph/export?candidates=true")
    cnow = {c["code"]: c for c in now["capabilities"]}
    cnow.update({c["code"]: {**c, "status": "rejected"} for c in now.get("retired", [])})
    inow = {i["code"]: i for i in now["implementations"]}
    _, cap_changed = cap_rows(g, p, [])
    maps = changed_maps(g, p)

    def set_status(kind, rid, decision):
        call(api, "POST", f"/graph/{kind}/{rid}/decision",
             {"decision": decision, "decided_by": by, "note": "rollback"})

    # Open everything the update or the decisions touched.
    for k in maps:
        if needs[k]["code"] in need_ids:
            set_status("needs", need_ids[needs[k]["code"]], "candidate")
    for code in set(cap_changed) | set(p["retiring"]):
        if cnow.get(code, {}).get("status") != "candidate":
            set_status("capabilities", ids.get(code) or caps[code]["id"], "candidate")
    for m in p["moves"]:
        if inow.get(m["code"], {}).get("status") not in (None, "candidate"):
            set_status("implementations", imap[m["code"]]["id"], "candidate")
    rows = [cc.cap_record(caps[k]) for k in cap_changed]
    irecs = []
    for m in p["moves"]:
        i = imap[m["code"]]
        irecs.append(cc.impl_record(i, source_keys) | {"kind": i["kind"], "parent": i.get("parent")})
    irecs.sort(key=lambda x: x["kind"] != "technology")
    raised = [x for x in done["links"] if "relevance_was" in x]
    lrows = []
    for x in raised:
        c, cat, need = x["key"]
        l = next(l for l in g["links"] if (l["capability"], l["category"], l.get("need")) == (c, cat, need))
        lrows.append({"capability": c, "category": cat, "need": need, "relevance": l["relevance"],
                      "note": l.get("note") or "", "state": l.get("state") or "INFERRED",
                      "source": l.get("source"), "locator": l.get("locator") or ""})
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": by, "summary": f"rollback: {WHY}",
        "capabilities": rows, "implementations": irecs, "links": lrows,
        "needs": [cc.need_row(needs[k], cats, needs[k]["map"]) for k in maps]})
    print("rollback update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    # Edges and library links back to their earlier state.
    for x in done["deps"]:
        set_status("dependencies", x["id"], "rejected" if x["was"] in (None, "rejected") else "approved")
    for x in done["links"]:
        if "was" in x:
            set_status("links", x["id"], "rejected" if x["was"] in (None, "rejected") else "approved")
    for x in reversed(done["library"]):
        call(api, "POST", f"/library/links/{x['id']}/decision",
             {"status": x["was"] or "rejected", "decided_by": by, "note": "rollback"})
    # New records out; earlier decisions back.
    for code in dc.NEW:
        if code in ids:
            set_status("capabilities", ids[code], "rejected")
    for code in dc.NEW_TECH:
        if code in inow:
            set_status("implementations", inow[code]["id"], "rejected")
    for kind, code, *_ in done["approved"]:
        if kind == "capability" and caps.get(code, {}).get("status") == "candidate":
            set_status("capabilities", ids[code], "candidate")
    failed = []

    def restore(kind, rid, rec):
        """The earlier approval, as it was recorded."""
        _, err = try_call(api, "POST", f"/graph/{kind}/{rid}/decision", {
            "decision": "approved", "decided_by": rec["decided_by"], "note": rec.get("decision_note") or "",
            "independent_check": rec.get("independent_check") or None})
        if err:
            failed.append((kind, rec["code"], err))

    for code in sorted(set(cap_changed) | set(p["retiring"])):
        if caps[code]["status"] == "approved":
            restore("capabilities", caps[code]["id"], caps[code])
    for m in p["moves"]:
        if imap[m["code"]]["status"] == "approved":
            restore("implementations", imap[m["code"]]["id"], imap[m["code"]])
    for k in maps:
        if needs[k]["status"] == "approved":
            restore("needs", need_ids[needs[k]["code"]], needs[k])
    # Candidates keep the decision they had (decided_by and note).
    again = set(cap_changed) | set(p["retiring"]) | {x[1] for x in done["approved"] if x[0] == "capability"}
    for code in sorted(again):
        c = caps.get(code)
        if c and c["status"] == "candidate" and c.get("decided_by"):
            call(api, "POST", f"/graph/capabilities/{c['id']}/decision", {
                "decision": "candidate", "decided_by": c["decided_by"], "note": c.get("decision_note") or ""})
    for m in p["moves"]:
        i = imap[m["code"]]
        if i["status"] == "candidate" and i.get("decided_by"):
            call(api, "POST", f"/graph/implementations/{i['id']}/decision", {
                "decision": "candidate", "decided_by": i["decided_by"], "note": i.get("decision_note") or ""})
    for k in maps:
        n = needs[k]
        if n["status"] == "candidate" and n.get("decided_by"):
            call(api, "POST", f"/graph/needs/{need_ids[n['code']]}/decision", {
                "decision": "candidate", "decided_by": n["decided_by"], "note": n.get("decision_note") or ""})
    for x in failed:
        print("NOT RESTORED:", *x)
    print("rolled back" if not failed else f"rolled back except {len(failed)} approvals")
    return 0 if not failed else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv))
