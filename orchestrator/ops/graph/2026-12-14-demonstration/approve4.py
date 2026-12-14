"""Maintainer decisions after demonstrate.py (semantic consolidation phase 3,
2026-12-14). Dry run by default; --apply posts.

    approve4.py API [--apply]

1. CM-WORKSHOP, reopened to replace W10 with mnt-fault-response, approved
   again.
2. The seventeen approved designs of the food technology records move to
   winter-protected-cultivation as realisations of the technology
   implementations demonstrate.py created there: each is reopened, moved
   with its content unchanged, and approved again.
3. The three approved capability records food-hydroponics, food-aquaponics
   and food-growing-environment-control are rejected with a note naming the
   technology that holds their content; their edges are rejected, the sensor
   edge carried over to winter-protected-cultivation.

Writes pre-approve4.json (the records as they were) before any change."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import demonstrate  # noqa: E402
from demonstrate import apply_qa  # noqa: E402

BY = "maintainer (via Claude Code, semantic consolidation 2026-12-14)"
DAY = demonstrate.DAY
HOME = "winter-protected-cultivation"
FOOD = {  # retired capability -> its designs (all approved)
    "food-hydroponics": ["hydro-aerotower", "hydro-cresco", "hydro-esp32-tower", "hydro-hectar",
                         "hydro-openhydroponics", "hydro-openroots", "hydro-printable-grow-tower",
                         "hydro-tidegrow"],
    "food-aquaponics": ["aqua-aponix-barrel", "aqua-blueprint-design-tools", "aqua-fao-tp589",
                        "aqua-oasys-ywam", "aqua-ose-greenhouse", "aqua-transfarm-baltic",
                        "aqua-yorklands-solar-greenhouse"],
    "food-growing-environment-control": ["ctrl-gardenpi", "ctrl-mycodo"],
}
CARRY = {("food-growing-environment-control", "comms-sensor-network"):
         (HOME, "comms-sensor-network")}


def main(argv):
    api, apply = argv[1].rstrip("/"), "--apply" in argv
    d = apply_qa.call(api, "GET", "/graph/export?candidates=true")
    sources = {s["id"]: s["key"] for s in apply_qa.call(api, "GET", "/graph/sources")}
    caps = {c["code"]: c for c in d["capabilities"]}
    impls = {i["code"]: i for i in d["implementations"]}
    needs = {n["code"]: n for n in apply_qa.call(api, "GET", "/graph/needs")}
    workshop = next(n for n in d["needs"] if (n.get("map") or {}).get("key") == "CM-WORKSHOP")
    assert workshop["status"] == "candidate", workshop["status"]
    assert "mnt-fault-response" in json.dumps(workshop["map"]), "demonstrate.py first"
    for cap, designs in FOOD.items():
        assert caps[cap]["status"] == "approved", cap
        assert impls[cap]["capability"] == HOME and impls[cap]["status"] == "candidate", cap
        on = sorted(i["code"] for i in d["implementations"] if i["capability"] == cap)
        assert on == sorted(designs), (cap, on)
        for code in designs:
            assert impls[code]["status"] == "approved" and not impls[code]["safety_critical"], code
    cap_ids = {c: v["id"] for c, v in caps.items()}
    edges = []  # active edges touching the three records: (capability, requires, id)
    for x in d["dependencies"]:
        key = (x["capability"], x["requires"])
        if set(key) & set(FOOD) and not any(e[:2] == list(key) for e in edges):
            ids = demonstrate._edge_id(api, cap_ids, *key, "active")
            assert len(ids) == 1, key
            edges.append([*key, ids[0]])
    json.dump({"graph_revision": d["graph_revision"],
               "implementations": [impls[c] for ds in FOOD.values() for c in ds],
               "capabilities": [caps[c] for c in FOOD], "edges": edges,
               "need": workshop}, open("pre-approve4.json", "w"), ensure_ascii=False)
    print("revision", d["graph_revision"], "| apply" if apply else "| dry run")

    # 1. CM-WORKSHOP.
    print("approve CM-WORKSHOP", workshop["code"])
    if apply:
        print("  ", apply_qa.call(api, "POST", f"/graph/needs/{needs[workshop['code']]['id']}"
                                  "/decision", {
            "decision": "approved", "decided_by": BY,
            "note": (f"Approved again {DAY} after W10 became mnt-fault-response (semantic "
                     "consolidation phase 3); nothing else in the map changed."
                     + demonstrate.previous(workshop))[:2000]}))

    # 2. The designs.
    for cap, designs in FOOD.items():
        for code in designs:
            i = impls[code]
            rec = demonstrate.impl_record(i, sources)
            rec["capability"], rec["technology"] = HOME, cap
            print("move", code, ":", cap, "->", HOME, "realising", cap)
            if not apply:
                continue
            path = f"/graph/implementations/{i['id']}/decision"
            apply_qa.call(api, "POST", path, {
                "decision": "candidate", "decided_by": BY,
                "note": f"Reopened {DAY} to move it to {HOME} as a realisation of technology "
                        f"{cap}; content unchanged."})
            r = apply_qa.call(api, "POST", "/graph/updates", {
                "origin": "maintainer", "proposed_by": demonstrate.PROPOSED_BY,
                "summary": f"{code}: moved to {HOME}, realises {cap}", "implementations": [rec]})
            assert not r["skipped"], r["skipped"]
            print("  ", r["counts"], apply_qa.call(api, "POST", path, {
                "decision": "approved", "decided_by": BY,
                "note": (f"Approved again {DAY} after moving from capability {cap} to {HOME} as a "
                         f"realisation of technology {cap}; content unchanged."
                         + demonstrate.previous(i))[:2000]})["status"])

    # 3. The capability records and their edges.
    for (cap, req), (new_cap, new_req) in CARRY.items():
        old = next(x for x in d["dependencies"] if (x["capability"], x["requires"]) == (cap, req))
        assert not any((x["capability"], x["requires"]) == (new_cap, new_req)
                       for x in d["dependencies"]), (new_cap, new_req)
        print("carry", cap, "->", req, "to", new_cap, "->", new_req)
        if apply:
            row = {k: old.get(k) for k in demonstrate.corrections.DEP_FIELDS}
            row.update({"capability": new_cap, "requires": new_req})
            print("  ", apply_qa.call(api, "POST", "/graph/updates", {
                "origin": "maintainer", "proposed_by": demonstrate.PROPOSED_BY,
                "summary": f"{cap} -> {req} carried to {new_cap}",
                "dependencies": [row]})["counts"])
    for cap_, req, eid in edges:
        print("reject edge", cap_, "->", req,
              "| carried over" if (cap_, req) in CARRY else "| retired with it")
        if apply:
            apply_qa.call(api, "POST", f"/graph/dependencies/{eid}/decision",
                          {"decision": "rejected", "decided_by": BY})
    for cap in FOOD:
        print("reject capability", cap)
        if apply:
            print("  ", apply_qa.call(api, "POST", f"/graph/capabilities/{caps[cap]['id']}"
                                      "/decision", {
                "decision": "rejected", "decided_by": BY,
                "note": (demonstrate.SUPERSEDED + f"a technology, now implementation {cap} of "
                        f"{HOME}; its approved designs moved there and were approved again. "
                        "The record is kept for its history."
                        + demonstrate.previous(caps[cap]))[:2000]})["status"])
    return 0


def rollback(api: str, pre: dict) -> int:
    """Back to pre-approve4.json: designs on their old capabilities and
    approved again, the three records approved again, their edges restored,
    CM-WORKSHOP reopened (demonstrate.py --rollback then restores its map)."""
    by, note = f"{BY} (rollback)", f"rollback of approve4.py ({DAY})"
    sources = {s["id"]: s["key"] for s in apply_qa.call(api, "GET", "/graph/sources")}
    ids = {c["code"]: c["id"] for c in apply_qa.call(api, "GET", "/graph/capabilities")}
    for c in pre["capabilities"]:
        print(c["code"], apply_qa.call(api, "POST", f"/graph/capabilities/{c['id']}/decision", {
            "decision": "approved", "decided_by": by,
            "note": (note + "." + demonstrate.previous(c))[:2000]})["status"])
    for i in pre["implementations"]:
        path = f"/graph/implementations/{i['id']}/decision"
        apply_qa.call(api, "POST", path, {"decision": "candidate", "decided_by": by, "note": note})
        apply_qa.call(api, "POST", "/graph/updates", {
            "origin": "maintainer", "proposed_by": by, "summary": note,
            "implementations": [demonstrate.impl_record(i, sources)]})
        print(i["code"], apply_qa.call(api, "POST", path, {
            "decision": "approved", "decided_by": by,
            "note": (note + "." + demonstrate.previous(i))[:2000]})["status"])
    for (cap, req), (new_cap, new_req) in CARRY.items():
        for eid in demonstrate._edge_id(api, ids, new_cap, new_req, "active"):
            apply_qa.call(api, "POST", f"/graph/dependencies/{eid}/decision",
                          {"decision": "rejected", "decided_by": by, "note": note})
    for cap_, req, eid in pre["edges"]:
        print("restore", cap_, "->", req, apply_qa.call(
            api, "POST", f"/graph/dependencies/{eid}/decision",
            {"decision": "approved", "decided_by": by, "note": note})["status"])
    need = next(n for n in apply_qa.call(api, "GET", "/graph/needs")
                if n["code"] == pre["need"]["code"])
    print("reopen CM-WORKSHOP", apply_qa.call(api, "POST", f"/graph/needs/{need['id']}/decision", {
        "decision": "candidate", "decided_by": by, "note": note})["status"])
    return 0


if __name__ == "__main__":
    if "--rollback" in sys.argv:
        sys.exit(rollback(sys.argv[1].rstrip("/"), json.load(open(sys.argv[3]))))
    sys.exit(main(sys.argv))
