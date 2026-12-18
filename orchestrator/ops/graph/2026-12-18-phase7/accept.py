"""Closeout phase 7 acceptance tests, run after apply.py --apply.

    accept.py API OUT

Positive: the graph holds what the approved register says. Negative: the
API refuses records that would bring a retired capability back. The
negative tests post as an agent (held, never stored) or ask for decisions
the API must refuse; nothing they send is stored as graph content."""
import json
import os
import sys
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import apply  # noqa: E402
import decisions as dc  # noqa: E402
import mapops  # noqa: E402

call = apply.call
results = []


def check(name, ok, detail=""):
    results.append((ok, name, detail))
    print("PASS" if ok else "FAIL", name, ("" if ok else f": {detail}")[:600])


def walk_links(x):
    if isinstance(x, dict):
        if "target_type" in x and "target_code" in x:
            yield x
        for v in x.values():
            yield from walk_links(v)
    elif isinstance(x, list):
        for v in x:
            yield from walk_links(v)


def positive(api, out):
    pre = json.load(open(os.path.join(out, "pre.json")))
    done = json.load(open(os.path.join(out, "done.json")))
    p, _ = apply.plan(pre)
    g = call(api, "GET", "/graph/export?candidates=true")
    live = {c["code"]: c for c in g["capabilities"]}
    retired = {c["code"]: c for c in g["retired"]}
    active = set(p["active"])

    check("172 live capabilities, as the register", set(live) == active,
          f"extra {sorted(set(live) - active)} missing {sorted(active - set(live))}")
    bad = [c for c in p["retiring"] if c not in retired]
    check("every retiring capability is retired", not bad, bad)
    note = f"Superseded {dc.DAY}"
    bad = [c for c in p["retiring"] if c in retired and not (retired[c].get("decision_note") or "").startswith(note)]
    check("every retired capability says where its content went", not bad, bad)
    bad = [c for c, n in dc.NEW.items() if live.get(c, {}).get("name") != n["name"]]
    check("new capabilities stored with their names", not bad, bad)
    renamed = {c: d["name"] for c, d in dc.D.items() if "name" in d and c in active}
    bad = [c for c, nm in renamed.items() if live[c]["name"] != nm]
    check("renamed capabilities read back renamed", not bad, bad)
    sc = [c for c in p["sc_inherit"] if not live[c]["safety_critical"]]
    check("safety-critical content kept its flag", not sc, sc)
    refused = {x[1] for x in done["refused"] if x[0] == "capability"}
    bad = [c for c in active if live[c]["status"] != "approved" and c not in refused]
    check("every live capability approved, or waiting for its review", not bad,
          [(c, live[c]["status"]) for c in bad])
    linked = {l["capability"] for l in g["links"]}
    bad = sorted(active - linked)
    check("every live capability has a need or domain link", not bad, bad)

    needs = {n["map"]["key"]: n for n in g["needs"] if (n.get("map") or {}).get("nodes")}
    problems = []
    for k, n in needs.items():
        mapops.check_map(n["map"], set(live), problems)
    check("every map node is a live capability and every rule names nodes or sets", not problems, problems)
    bad = [k for k in needs if apply.bare(needs[k]["map"]) != apply.bare(p["maps_after"][k])]
    check("every map is the register's map", not bad, bad)
    bad = [(k, f) for k, fields in p["need_fields"].items() for f, v in fields.items() if needs[k].get(f) != v]
    check("changed thresholds stored", not bad, bad)

    impls = [i for i in g["implementations"] if i["status"] != "rejected"]
    bad = [i["code"] for i in impls if i["capability"] not in live]
    check("no live technology, design or reference under a retired capability", not bad, bad)
    tech = {i["code"]: i["capability"] for i in impls if i["kind"] == "technology"}
    bad = [i["code"] for i in impls if i.get("technology") and tech.get(i["technology"]) != i["capability"]]
    check("every design and reference sits with its technology's capability", not bad, bad)
    want = {m["code"]: m["to"] for m in p["moves"]}
    got = {i["code"]: i["capability"] for i in impls}
    bad = [c for c, t in want.items() if got.get(c) != t]
    check("76 implementations moved as listed", not bad, bad)
    bad = [c for c, t in dc.NEW_TECH.items() if got.get(c) != t["capability"]]
    check("crop rotation is a technology of soil cover", not bad, bad)
    bad = [(d["capability"], d["requires"]) for d in g["dependencies"]
           if d["capability"] not in live or d["requires"] not in live]
    check("no active dependency names a retired capability", not bad, bad)
    have = {(d["capability"], d["requires"]) for d in g["dependencies"]}
    bad = [(d["capability"], d["requires"]) for d in p["deps_out"] + p["deps_new"]
           if (d["capability"], d["requires"]) not in have]
    check("moved and new dependencies active", not bad, bad)
    lib = list(walk_links(call(api, "GET", "/library/export")))
    bad = [(l["id"], l["target_code"]) for l in lib if l["target_type"] == "capability"
           and l["target_code"] in retired and l["target_code"] in p["retiring"]]
    check("no live library link names a retired capability", not bad, bad)
    bad = [l["id"] for l in lib if l["target_type"] == "capability" and l["target_code"] ==
           "winter-protected-cultivation" and l["id"] in {m["id"] for m in p["lib_moves"] if m["record"] == "CAP14"}]
    check("the livestock library record no longer reaches protected cultivation", not bad, bad)
    check("export reports no problems", not g["problems"], g["problems"])
    return g, done


def negative(api, g, done):
    agent = {"origin": "applied-commons", "proposed_by": "phase 7 acceptance (negative test)",
             "summary": "negative test: retired capabilities"}
    r = call(api, "POST", "/graph/updates", {**agent, "implementations": [
        {"code": "p7-negative-design", "capability": "ws-casting-forging", "name": "Negative test furnace",
         "pathway": "fabricate", "kind": "technology"}]})
    check("a technology under a retired capability is refused",
          any("no usable capability" in s for s in r["skipped"]) and not any(
              k.endswith(("created", "updated")) for k in r["counts"]), r)
    r = call(api, "POST", "/graph/updates", {**agent, "dependencies": [
        {"capability": "food-aquaculture", "requires": "mat-essential-chemicals", "kind": "requires"}]})
    check("a dependency on a retired capability is refused",
          any("retired" in s for s in r["skipped"]) and not r["counts"].get("capability_dependencies_created"), r)
    r = call(api, "POST", "/graph/updates", {**agent, "links": [
        {"capability": "soil-amendments", "category": "Food and nutrition"}]})
    check("a link to a retired capability is refused",
          any("retired" in s for s in r["skipped"]) and not r["counts"].get("capability_links_created"), r)
    old = next(c for c in g["retired"] if c["code"] == "food-basket-planning")
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": "phase 7 acceptance (negative test)",
        "summary": "negative test: a retired code posted again",
        "capabilities": [{"code": old["code"], "name": old["name"], "description": "negative test"}]})
    again = {c["code"]: c for c in call(api, "GET", "/graph/export?candidates=true")["retired"]}
    check("a capability posted under a retired code is kept retired, unchanged",
          r["counts"].get("capabilities_kept") == 1 and again["food-basket-planning"] == old, r)
    bad_map = {"key": "CM-X", "nodes": [{"key": "X1", "capability": "con-exercises"}],
               "rules": [{"level": "minimum", "expr": {"all": ["con-exercises"]}}]}
    problems = []
    mapops.check_map(bad_map, {c["code"] for c in g["capabilities"]}, problems)
    check("a map naming a retired capability fails the map check", bool(problems), problems)
    waiting = [x[1] for x in done["refused"] if x[0] == "capability"]
    ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    live = {c["code"]: c for c in g["capabilities"]}
    sc = [c for c in waiting if live.get(c, {}).get("safety_critical")]
    if sc:
        try:
            call(api, "POST", f"/graph/capabilities/{ids[sc[0]]}/decision",
                 {"decision": "approved", "decided_by": "phase 7 acceptance (negative test)"})
            check(f"approving {sc[0]} (safety-critical, changed) without its review is refused", False,
                  "it was approved")
        except urllib.error.HTTPError as e:
            check(f"approving {sc[0]} (safety-critical, changed) without its review is refused",
                  e.code == 409, e.code)
    else:
        check("a safety-critical capability waits for review", False, "none waiting")


def main(argv):
    api, out = argv[1].rstrip("/"), argv[2]
    g, done = positive(api, out)
    if all(r[0] for r in results):
        negative(api, g, done)
    else:
        print("negative tests not run: the positive tests failed")
    failed = [r for r in results if not r[0]]
    print(f"{len(results) - len(failed)} passed, {len(failed)} failed")
    json.dump([{"ok": ok, "test": n, "detail": str(d)[:2000]} for ok, n, d in results],
              open(os.path.join(out, "accept.json"), "w"), indent=1)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
