"""Phase 8 (2026-12-17), database architecture correction: the data
(policies/database-architecture-correction.md).

1. Centrifugal pumps, the specialisation example (section 2): a generic
   technology, a sealed and a magnetic-drive specialisation, their parts and
   typed relations, from two checked sources.
2. The six engineering packs as designs of their technologies, each pack
   revision registered by its manifest's SHA-256 (section 8).
3. Candidate links for the library records the packs cite (section 7); the
   maintainer confirms or rejects them.

    p8_graph.py API OUT/ AC_REPO [--apply]
    p8_graph.py --rollback OUT/ API

Posts as the maintainer: the token is read from AC_MAINTAINER_TOKEN_FILE
(default /etc/ac-maintainer/token)."""
import hashlib
import importlib.util
import json
import os
import sys
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "cc", os.path.join(HERE, "..", "2026-12-14-capability-approval", "capcorrect.py"))
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
call = cc.call

DAY = "2026-12-17"
BY = "maintainer (phase 8 go-ahead 2026-12-17; applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), phase 8 database architecture correction 2026-12-17"
WHY = "phase 8: technology specialisation and relations (centrifugal pumps); packs as designs"

DOE = "doe-hi-pumping-sourcebook-2006"
PATENT = "us-patent-5248245"
SOURCES = [
    {"key": DOE, "family": "us-doe", "source_type": "book_manual",
     "title": "Improving Pumping System Performance: A Sourcebook for Industry (second edition)",
     "uri": "https://www.energy.gov/sites/prod/files/2014/05/f16/pump.pdf",
     "revision": "Second edition, May 2006",
     "bibliographic": {"publisher": "U.S. Department of Energy, Industrial Technologies Program",
                       "authors": "Lawrence Berkeley National Laboratory, Resource Dynamics Corporation and "
                                  "the Alliance to Save Energy, with the Hydraulic Institute",
                       "year": 2006, "report": "DOE/GO-102006-2079", "osti": "1216306"},
     "source_quality": "high", "source_authority": "established-reference",
     "attribution": "U.S. Department of Energy and Hydraulic Institute"},
    {"key": PATENT, "family": "uspto", "source_type": "other",
     "title": "US 5,248,245: Magnetically coupled centrifugal pump with improved casting and lubrication",
     "uri": "https://patents.google.com/patent/US5248245A/en", "revision": "granted 1993-09-28",
     "bibliographic": {"inventors": "Behnke, Gussert", "assignee": "Ingersoll-Dresser Pump Company",
                       "filed": "1992-11-02", "granted": "1993-09-28"},
     "source_quality": "medium", "source_authority": "manufacturer"},
]

# code: (capability, name, description, pathway, parent)
TECHNOLOGIES = {
    "centrifugal-pump": (
        "water-lifting", "Centrifugal pumps",
        "An impeller adds kinetic energy to the liquid and the pump converts it into pressure. The most common "
        "type of pump: simple and safe to operate, little maintenance and long operating lives; most are driven "
        "by AC electric motors (DOE/Hydraulic Institute 2006, pp. 3-5, 14). Specialised by how the drive "
        "reaches the impeller: through a sealed shaft, or by a magnetic drive with no shaft seal.",
        "purchase", None),
    "centrifugal-pump-sealed": (
        "water-lifting", "Centrifugal pumps with a shaft seal",
        "The motor turns the impeller through a shaft that enters the casing; packing or a mechanical seal "
        "closes that opening. Mechanical seals, used in the majority of pumps sold today, leak less than "
        "packing but cost more and are harder to repair or replace. Packing and seals are replaced "
        "periodically (DOE/Hydraulic Institute 2006, pp. 4, 16, 21).",
        "purchase", "centrifugal-pump"),
    "centrifugal-pump-magnetic": (
        "water-lifting", "Magnetic-drive (sealless) centrifugal pumps",
        "The impeller and its bearings sit behind a thin can-shaped shell, isolated from the drive; magnets on "
        "either side of the shell turn the impeller, so no rotary seal is needed. The pumped liquid lubricates "
        "and cools the bearings and must be free of particles. Metal shells lose power to eddy currents; "
        "non-metallic shells do not. Chosen where leaks are unacceptable, such as hydrocarbons (US 5,248,245).",
        "purchase", "centrifugal-pump"),
    "mechanical-shaft-seal": (
        "mech-power-transmission", "Mechanical shaft seals",
        "Seals the opening where a rotating pump shaft enters the casing. Used in the majority of pumps sold "
        "today: more effective than packing, more expensive and harder to repair or replace. Common causes of "
        "seal problems are contaminated seal faces, overheating from inadequate lubrication, and improper "
        "installation (DOE/Hydraulic Institute 2006, pp. 16, 21).",
        "purchase", None),
    "magnetic-coupling": (
        "mech-power-transmission", "Magnetic couplings",
        "Drives a shaft through a closed wall: magnets on the driving side turn magnets on the driven side "
        "across a thin isolating shell, so no shaft passes through the wall and no rotary seal is needed. Metal "
        "shells lose power to eddy currents; non-metallic shells do not (US 5,248,245).",
        "purchase", None),
    "pump-seal-replacement": (
        "water-operation-maintenance", "Pump packing and seal replacement",
        "Packing squeezes against the pump shaft and needs frequent adjustment to keep the right cooling and "
        "lubrication leakage; its life depends on service conditions, the packing material and the care taken "
        "installing and adjusting it. Mechanical seals are replaced when they fail; contamination, poor "
        "lubrication and bad installation are the common causes (DOE/Hydraulic Institute 2006, pp. 4, 16).",
        "practice", None),
    "food-propagation-benches": (
        "food-sowing-transplanting", "Propagation benches",
        "Raised benches that hold seed trays and pots at working height for propagation in a greenhouse or "
        "polytunnel.", "fabricate", None),
}

# (technology, kind, related, state, source, locator, note)
RELATIONS = [
    ("centrifugal-pump", "enabled-by", "mech-electric-motors", "SUPPORTED", DOE,
     "p. 5, Pumping System Basics", "Most pumps are driven by AC electric motors."),
    ("centrifugal-pump-sealed", "composed-of", "mechanical-shaft-seal", "SUPPORTED", DOE,
     "p. 16, Packing/Mechanical Seal Replacement", "Packing or a mechanical seal where the shaft enters the casing."),
    ("centrifugal-pump-magnetic", "composed-of", "magnetic-coupling", "SUPPORTED", PATENT,
     "Detailed description", "Magnets on opposite sides of the isolating shell drive the impeller."),
    ("centrifugal-pump-magnetic", "alternative-to", "centrifugal-pump-sealed", "SUPPORTED", PATENT,
     "Background of the invention", "The isolating shell eliminates the rotary seal."),
    ("centrifugal-pump", "manufactured-with", "ws-sand-casting", "INFERRED", None, "",
     "Casings and impellers are commonly cast; not checked against a source."),
    ("centrifugal-pump-sealed", "maintained-with", "pump-seal-replacement", "SUPPORTED", DOE,
     "pp. 4, 16", "Packing and mechanical seals are replaced periodically."),
]

# pack: (technology, capability, safety_critical)
PACKS = {
    "AC-BP-WB": ("ws-fixture-tables", "ws-woodworking", False),
    "AC-BP-SH": ("ws-fixture-tables", "ws-woodworking", False),
    "AC-BP-ST": ("ws-modular-storage", "ws-workshop-handling-storage", False),
    "AC-BP-DR": ("timber-air-drying", "timber-drying", True),
    "AC-BP-PB": ("food-propagation-benches", "food-sowing-transplanting", False),
    "AC-BP-CH": ("poultry-mobile-housing", "food-small-livestock", True),
}
REVISION_STATUS = {"A": "superseded", "B": "draft"}

LIB = "ac-tool-library:"
# (record, target_type, target, basis)
LINKS = [
    (LIB + "items:X001", "implementation", "timber-mechanised-sawmilling",
     "Portable band sawmill: mechanised sawmilling. Cited by AC-BP-DR revision B."),
    (LIB + "items:X002", "capability", "timber-drying",
     "Timber drying kiln dries timber. Cited by AC-BP-DR revision B."),
    (LIB + "items:X142", "implementation", "ws-modular-storage",
     "Reusable storage rack system: modular workshop storage. Cited by AC-BP-ST revision B."),
    (LIB + "items:A022", "capability", "food-sowing-transplanting",
     "Seed tray blocker, for sowing. Cited by AC-BP-PB revision B."),
    (LIB + "process_routes:PROC08", "capability", "timber-sawmilling",
     "Saw and condition timber: sawing. Cited by AC-BP-DR revision B."),
    (LIB + "process_routes:PROC08", "capability", "timber-drying",
     "Saw and condition timber: conditioning. Cited by AC-BP-DR revision B."),
]


def design_code(pack):
    return pack.lower()


def revisions(repo):
    """(pack, revision, manifest path, sha256, title) for every pack revision."""
    found = []
    for pack in PACKS:
        for rev in sorted(os.listdir(os.path.join(repo, "packs", pack))):
            path = os.path.join(repo, "packs", pack, rev, "manifest.json")
            if not os.path.isfile(path):
                continue
            raw = open(path, "rb").read()
            found.append((pack, rev, f"packs/{pack}/{rev}/manifest.json",
                          hashlib.sha256(raw).hexdigest(), json.loads(raw)["title"]))
    return found


def update(revs):
    impls = [{"code": c, "capability": cap, "name": n, "description": d, "pathway": pw,
              "kind": "technology", "parent": parent, "role": "candidate_implementation"}
             for c, (cap, n, d, pw, parent) in TECHNOLOGIES.items()]
    titles = {p: t for p, r, _path, _sha, t in revs if r == "B"}
    for pack, (tech, cap, sc) in PACKS.items():
        impls.append({"code": design_code(pack), "capability": cap, "name": titles[pack],
                      "description": f"Engineering pack {pack}; its revisions are in the AC repository at "
                                     f"packs/{pack}/.",
                      "pathway": "fabricate", "kind": "design", "technology": tech,
                      "licence_class": "share-alike", "safety_critical": sc,
                      "role": "candidate_implementation"})
    return {
        "origin": "maintainer", "proposed_by": PROPOSER, "summary": WHY, "sources": SOURCES,
        "implementations": impls,
        "relations": [{"technology": t, "kind": k, "related": r, "state": s, "source": src,
                       "locator": loc, "note": note} for t, k, r, s, src, loc, note in RELATIONS],
        "revisions": [{"design": design_code(p), "pack": p, "revision": r, "manifest_path": path,
                       "manifest_sha256": sha, "status": REVISION_STATUS.get(r, "draft")}
                      for p, r, path, sha, _t in revs],
    }


def main(argv):
    if argv[1:2] == ["--rollback"]:
        return rollback(argv[2], argv[3])
    api, out, repo = argv[1], argv[2], argv[3]
    os.makedirs(out, exist_ok=True)
    before = call(api, "GET", "/graph/export?candidates=true")
    json.dump(before, open(os.path.join(out, "before.json"), "w"))
    caps = {c["code"]: c for c in before["capabilities"]}
    impls = {i["code"]: i for i in before["implementations"]}
    names = {i["name"].lower(): i["code"] for i in impls.values()
             if i.get("kind") == "technology" and i["status"] != "rejected"}
    revs = revisions(repo)
    problems = []
    if not cc.maintainer_headers():
        problems.append("the maintainer token is not readable")
    if "kind" not in next(iter(impls.values())):
        problems.append("the export has no kinds: migration 035 has not run")
    for code, (cap, name, *_rest) in TECHNOLOGIES.items():
        if code in impls:
            problems.append(f"{code}: already exists ({impls[code]['status']})")
        if names.get(name.lower(), code) != code:
            problems.append(f"{code}: the technology {names[name.lower()]} has the name {name!r}")
        if caps.get(cap, {}).get("status") != "approved":
            problems.append(f"{code}: capability {cap} is not approved")
    named = {t for _t, _k, r, *_ in RELATIONS for t in (_t, r)} | {t for t, _c, _s in PACKS.values()}
    for code in sorted(named - set(TECHNOLOGIES)):
        i = impls.get(code)
        if i is None or i.get("kind") != "technology" or i["status"] == "rejected":
            problems.append(f"{code}: not a live technology")
    for pack, (tech, cap, sc) in PACKS.items():
        if design_code(pack) in impls:
            problems.append(f"{design_code(pack)}: already exists")
        if caps.get(cap, {}).get("status") != "approved":
            problems.append(f"{pack}: capability {cap} is not approved")
        if {r for p, r, *_ in revs if p == pack} != set(REVISION_STATUS):
            problems.append(f"{pack}: revisions {[r for p, r, *_ in revs if p == pack]}")
    for code, (cap, name, _d, pw, parent) in TECHNOLOGIES.items():
        print(f"TECH {cap} / {code}{' < ' + parent if parent else ''} | {name} | {pw}")
    for t, k, r, s, src, loc, _n in RELATIONS:
        print(f"REL  {t} {k} {r} | {s} {src or ''} {loc}")
    for p, r, path, sha, title in revs:
        tech, cap, sc = PACKS[p]
        print(f"PACK {design_code(p)} ({tech}, {cap}{', SAFETY' if sc else ''}) {r} "
              f"{REVISION_STATUS[r]} {sha[:12]} | {title}")
    for rec, tt, target, _b in LINKS:
        print(f"LINK {rec} -> {tt} {target} (candidate)")
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0

    r = call(api, "POST", "/graph/updates", update(revs))
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"], "| quarantined", r.get("quarantined"))
    links = []
    for rec, tt, target, basis in LINKS:
        try:
            row = call(api, "POST", "/library/links", {
                "record": rec, "target_type": tt, "target": target, "basis": basis,
                "status": "candidate", "decided_by": BY,
                "note": f"phase 8 {DAY}: a library record a pack cites, resolved to its canonical record"})
            links.append(row["id"])
        except urllib.error.HTTPError as e:
            problems.append(f"link {rec} -> {target}: {e.code} {e.read().decode()[:200]}")
    after = call(api, "GET", "/graph/export?candidates=true")
    json.dump(after, open(os.path.join(out, "after.json"), "w"))
    rel_ids = [x["id"] for x in after["relations"]
               if (x["technology"], x["kind"], x["related"]) in {(t, k, rr) for t, k, rr, *_ in RELATIONS}]
    json.dump({"update": r["update_id"], "technologies": list(TECHNOLOGIES),
               "designs": [design_code(p) for p in PACKS], "relations": rel_ids, "links": links,
               "revisions": [[p, rv] for p, rv, *_ in revs]},
              open(os.path.join(out, "done.json"), "w"), indent=1)
    problems += check(after, revs)
    print("revision", after["graph_revision"], "| relations", len(rel_ids), "| links", len(links),
          "| design revisions", len(after["design_revisions"]))
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
    return 0 if not (r["skipped"] or problems) else 3


def check(after, revs):
    """What the export says now against what was posted."""
    impls = {i["code"]: i for i in after["implementations"]}
    found = []
    for code, (cap, _n, _d, _pw, parent) in TECHNOLOGIES.items():
        i = impls.get(code)
        if i is None or i["kind"] != "technology" or i.get("parent") != parent:
            found.append(f"{code}: {i and (i['kind'], i.get('parent'))}")
    for pack, (tech, cap, _sc) in PACKS.items():
        i = impls.get(design_code(pack))
        want = ("design", tech, cap, impls.get(tech, {}).get("capability"))
        got = i and (i["kind"], i.get("technology"), i["capability"], i.get("primary_capability"))
        if got != want:
            found.append(f"{design_code(pack)}: {got}, expected {want}")
    have = {(x["technology"], x["kind"], x["related"]) for x in after["relations"]}
    found += [f"relation {t} {k} {r} missing" for t, k, r, *_ in RELATIONS if (t, k, r) not in have]
    registered = {(x["pack"], x["revision"]): x["manifest_sha256"] for x in after["design_revisions"]}
    found += [f"{p} {r}: registered {registered.get((p, r))}, manifest {sha}"
              for p, r, _path, sha, _t in revs if registered.get((p, r)) != sha]
    return found


def rollback(out, api):
    done = json.load(open(os.path.join(out, "done.json")))
    note = f"rollback of phase 8 data {DAY}"
    for link in done["links"]:
        call(api, "POST", f"/library/links/{link}/decision",
             {"status": "rejected", "decided_by": BY + " (rollback)", "note": note})
    for rel in done["relations"]:
        call(api, "POST", f"/graph/relations/{rel}/decision",
             {"decision": "rejected", "decided_by": BY + " (rollback)", "note": note})
    now = {i["code"]: i for i in call(api, "GET", "/graph/export?candidates=true")["implementations"]}
    revs = [r for r in call(api, "GET", "/graph/export?candidates=true")["design_revisions"]
            if [r["pack"], r["revision"]] in done["revisions"]]
    if revs:
        call(api, "POST", "/graph/updates", {
            "origin": "maintainer", "proposed_by": PROPOSER + " (rollback)", "summary": note,
            "revisions": [dict({k: r[k] for k in ("design", "pack", "revision", "manifest_path",
                                                    "manifest_sha256")}, status="withdrawn", note=note)
                          for r in revs]})
    for code in done["designs"] + list(reversed(done["technologies"])):
        if code in now and now[code]["status"] != "rejected":
            call(api, "POST", f"/graph/implementations/{now[code]['id']}/decision",
                 {"decision": "rejected", "decided_by": BY + " (rollback)", "note": note})
    print("rejected", len(done["links"]), "links,", len(done["relations"]), "relations,",
          len(done["designs"]), "designs,", len(done["technologies"]), "technologies; withdrew",
          len(revs), "revisions; update", done["update"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
