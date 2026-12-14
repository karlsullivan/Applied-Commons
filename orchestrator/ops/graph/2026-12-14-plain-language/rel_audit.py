"""Relationship audit (maintainer decision 2026-12-14): semantic correctness
over completeness. Most dependencies were inferred from the order of each
map's steps ("CM-X A -> B"); an edge stays only where one function needs or
genuinely gains from the other. Removed edges are rejected, not deleted, so
each can be restored. Four edges are added: three carry a merged
capability's real dependency to the capability that absorbed it, one
reverses an edge recorded the wrong way round. Three edges gain the
condition under which they hold.

    rel_audit.py API OUT/ [--show] [--apply]
    rel_audit.py --rollback OUT/ API"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "cc", os.path.join(HERE, "..", "2026-12-14-capability-approval", "capcorrect.py"))
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
call, DEP_FIELDS = cc.call, cc.DEP_FIELDS

DAY = "2026-12-14"
BY = "maintainer (relationship audit 2026-12-14, applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), relationship audit 2026-12-14"
T = "a step order from the map template, not a precondition"
A = "the assess step of a template: the function does not depend on it"
F = "forced association: no functional link"
M = "edge of a capability merged on 2026-12-14"
R = "redundant: already holds through another edge"

REMOVE = [
    ("care-assistive-access", "care-safeguarding", "requires", T),
    ("care-carer-support", "con-recovery-priorities", "benefits-from", F),
    ("care-carer-support", "care-safeguarding", "requires", T),
    ("care-childcare-access", "care-safeguarding", "requires", "registered providers carry their own safeguarding"),
    ("care-safeguarding", "care-needs-preferences", "requires", T),
    ("care-service-access-transport", "care-needs-preferences", "requires", A),
    ("clo-fabric-supply", "clo-needs-assessment", "requires", A),
    ("clo-footwear-care", "clo-needs-assessment", "requires", A),
    ("clo-garment-assembly", "clo-needs-assessment", "requires", A),
    ("clo-garment-assembly", "textile-clothing-production", "requires", "making garments does not depend on mending"),
    ("clo-knit-weave", "clo-needs-assessment", "requires", A),
    ("clo-protective-clothing", "clo-needs-assessment", "requires", A),
    ("con-disruption-scenarios", "con-service-criticality", "requires", T),
    ("con-essential-inventories", "store-cold-chain-monitoring", "benefits-from", F),
    ("con-essential-inventories", "con-recovery-priorities", "requires", M),
    ("con-exercises", "con-essential-inventories", "benefits-from", T),
    ("con-exercises", "con-safe-restoration", "benefits-from", T),
    ("con-exercises", "con-warning-coordination", "benefits-from", T),
    ("con-exercises", "con-recovery-priorities", "requires", M),
    ("con-fallback-supply", "con-recovery-priorities", "requires", M),
    ("con-recovery-priorities", "con-disruption-scenarios", "requires", M),
    ("con-recovery-priorities", "con-service-criticality", "requires", M),
    ("con-safe-restoration", "con-recovery-priorities", "requires", M),
    ("con-warning-coordination", "con-recovery-priorities", "requires", M),
    ("elec-demand-management", "elec-site-distribution", "requires", T),
    ("elec-service-maintenance", "mnt-restoration-records", "benefits-from", F),
    ("elec-service-maintenance", "elec-site-distribution", "requires", T),
    ("env-soil-weather-monitoring", "soil-zone-assessment", "requires", T),
    ("exc-demand-aggregation", "liv-market-delivery", "feedback", F),
    ("exc-performance-review", "exc-delivery-collection", "benefits-from", T),
    ("exc-performance-review", "exc-dispute-resolution", "benefits-from", T),
    ("exc-performance-review", "exc-preparation-tracing", "benefits-from", T),
    ("exc-performance-review", "exc-settlement", "benefits-from", T),
    ("exc-performance-review", "exc-procurement-orders", "requires", T),
    ("exc-preparation-tracing", "exc-procurement-orders", "requires", T),
    ("exc-settlement", "exc-procurement-orders", "benefits-from", F),
    ("exc-terms-offers", "exc-demand-aggregation", "requires", T),
    ("farm-traction-earthmoving", "mnt-fault-response", "requires", "no basis given: repair is not a precondition of use"),
    ("food-farm-tools-self-build", "mnt-fault-response", "benefits-from", F),
    ("gov-disputes-protection", "gov-membership-rights", "requires", T),
    ("gov-disputes-protection", "gov-roles-authority", "requires", T),
    ("gov-finance-controls", "gov-ownership-legal", "requires", "informal groups manage money without a legal form"),
    ("gov-membership-rights", "gov-ownership-legal", "requires", T),
    ("gov-membership-rights", "gov-purpose-scope", "requires", T),
    ("gov-review-reporting", "gov-disputes-protection", "benefits-from", T),
    ("gov-review-reporting", "gov-risk-accountability", "benefits-from", T),
    ("gov-review-reporting", "gov-roles-authority", "requires", T),
    ("gov-risk-accountability", "gov-roles-authority", "requires", T),
    ("gov-roles-authority", "gov-membership-rights", "requires", T),
    ("gov-roles-authority", "gov-ownership-legal", "requires", T),
    ("gov-succession-closure", "gov-finance-controls", "benefits-from", T),
    ("gov-succession-closure", "gov-membership-rights", "requires", T),
    ("infra-inspection-maintenance", "infra-site-assessment", "requires", T),
    ("infra-site-access-routes", "infra-site-assessment", "requires", R),
    ("infra-surface-water-drainage", "shel-moisture-exclusion", "benefits-from", "a scope boundary, not a dependency"),
    ("infra-surface-water-drainage", "infra-layout-access-planning", "requires", T),
    ("infra-utility-interfaces", "infra-site-assessment", "requires", R),
    ("liv-capacity-costing", "con-recovery-priorities", "benefits-from", F),
    ("liv-capacity-costing", "liv-proposition", "requires", M),
    ("liv-cash-management", "con-recovery-priorities", "benefits-from", F),
    ("liv-cash-management", "liv-economics", "requires", T),
    ("liv-cash-management", "liv-market-delivery", "requires", T),
    ("liv-compliant-production", "liv-capacity-costing", "requires", M),
    ("liv-compliant-production", "liv-proposition", "requires", T),
    ("liv-economics", "liv-capacity-costing", "requires", M),
    ("liv-market-delivery", "liv-compliant-production", "requires", T),
    ("liv-market-delivery", "liv-demand-evidence", "requires", T),
    ("liv-review-decision", "liv-cash-management", "requires", T),
    ("liv-review-decision", "liv-compliant-production", "requires", T),
    ("liv-review-decision", "liv-market-delivery", "requires", T),
    ("mat-balance-economics", "mat-collection-storage", "benefits-from", T),
    ("mat-fitness-verification", "mat-item-recovery", "benefits-from", T),
    ("mat-fitness-verification", "mat-stock-preparation", "benefits-from", T),
    ("mat-item-recovery", "mat-collection-storage", "requires", T),
    ("mat-item-recovery", "waste-solid-recovery", "requires", T),
    ("mat-regional-recycling", "exc-delivery-collection", "benefits-from", F),
    ("mat-regional-recycling", "waste-solid-recovery", "requires", R),
    ("mat-stock-preparation", "mat-collection-storage", "requires", T),
    ("mat-stock-preparation", "waste-solid-recovery", "requires", T),
    ("mnt-criticality", "mnt-asset-register", "requires", M),
    ("mnt-defect-inspection", "mnt-tasks-triggers", "requires", "operator checks need no schedule"),
    ("mnt-reliability-renewal", "mnt-asset-register", "requires", R),
    ("mnt-reliability-renewal", "mnt-criticality", "requires", M),
    ("mnt-spares-services", "mnt-criticality", "requires", M),
    ("mnt-tasks-triggers", "mnt-criticality", "requires", M),
    ("mob-equipment-maintenance", "mnt-restoration-records", "benefits-from", F),
    ("mob-journey-coordination", "mob-trip-load-needs", "requires", A),
    ("mob-onsite-handling", "mob-trip-load-needs", "requires", A),
    ("mob-safe-handling-transfer", "mob-trip-load-needs", "requires", A),
    ("mob-walking-routes", "mob-trip-load-needs", "requires", A),
    ("trans-light-cargo", "mob-trip-load-needs", "requires", A),
    ("off-grid-cold-storage", "store-storage-planning", "requires", T),
    ("store-hermetic-dry-storage", "store-storage-planning", "requires", T),
    ("store-root-cellar", "store-storage-planning", "requires", T),
    ("store-cold-chain-monitoring", "store-packaging-traceability", "requires", F),
    ("san-handwashing", "san-sanitation-safety-planning", "requires", A),
    ("san-operation-maintenance", "mnt-restoration-records", "benefits-from", F),
    ("san-operation-maintenance", "san-toilet-containment", "requires", T),
    ("shel-indoor-climate-control", "elec-service-maintenance", "benefits-from", F),
    ("shel-indoor-climate-control", "mnt-restoration-records", "benefits-from", F),
    ("shel-moisture-exclusion", "shel-building-energy-design", "requires", T),
    ("shel-ventilation-moisture", "elec-demand-management", "benefits-from", "power quality belongs to distribution, not demand management"),
    ("shel-ventilation-moisture", "mech-machine-power", "benefits-from", F),
    ("shel-ventilation-moisture", "shel-insulation-airtightness", "benefits-from", "recorded the wrong way round: the airtight envelope needs the ventilation"),
    ("shr-asset-inventory", "shr-ownership-custody", "requires", T),
    ("shr-availability-condition", "con-recovery-priorities", "benefits-from", F),
    ("shr-availability-condition", "mnt-restoration-records", "benefits-from", F),
    ("shr-availability-condition", "shr-asset-inventory", "requires", T),
    ("shr-competence-check", "shr-asset-inventory", "requires", T),
    ("shr-funding-renewal", "shr-availability-condition", "benefits-from", T),
    ("shr-funding-renewal", "shr-ownership-custody", "requires", T),
    ("shr-ownership-custody", "shr-demand-eligibility", "requires", T),
    ("shr-portfolio-review", "shr-funding-renewal", "benefits-from", M),
    ("shr-portfolio-review", "liv-demand-evidence", "feedback", M),
    ("shr-portfolio-review", "shr-access-allocation", "requires", M),
    ("shr-portfolio-review", "shr-checkout-return", "requires", M),
    ("skl-competence-assessment", "skl-performance-criteria", "requires", M),
    ("skl-knowledge-retention", "skl-skill-records", "benefits-from", T),
    ("skl-knowledge-retention", "skl-competence-assessment", "requires", T),
    ("skl-knowledge-retention", "skl-learning-materials", "requires", T),
    ("skl-learning-materials", "skl-task-skill-gaps", "requires", A),
    ("skl-performance-criteria", "skl-learning-materials", "requires", M),
    ("skl-performance-criteria", "skl-task-skill-gaps", "requires", M),
    ("skl-practice-environment", "skl-performance-criteria", "requires", M),
    ("skl-practice-environment", "skl-task-skill-gaps", "requires", A),
    ("skl-supervised-instruction", "skl-learning-materials", "requires", "apprenticeship and demonstration need no written materials"),
    ("skl-supervised-instruction", "skl-performance-criteria", "requires", M),
    ("soil-cover-organic-matter", "soil-rotation-planning", "requires", T),
    ("soil-erosion-compaction", "soil-rotation-planning", "requires", T),
    ("soil-nutrient-acidity", "soil-rotation-planning", "requires", "liming and feeding do not depend on the rotation"),
    ("soil-rotation-planning", "env-soil-weather-monitoring", "requires", T),
    ("soil-rotation-planning", "soil-zone-assessment", "requires", T),
    ("timber-drying", "ws-woodworking", "feedback", F),
    ("timber-identification-sorting", "timber-supply", "requires", T),
    ("timber-sawmilling", "liv-economics", "feedback", "a purchasing note, not a dependency"),
    ("timber-stock-storage", "ws-woodworking", "feedback", F),
    ("timber-stock-storage", "timber-grading", "requires", T),
    ("waste-solid-recovery", "mat-source-demand", "requires", A),
    ("water-operation-maintenance", "safe-water-storage", "benefits-from", F),
    ("water-quality-testing", "water-disinfection", "benefits-from", "recorded the wrong way round, and covered by water-treatment-selection"),
    ("water-treatment-selection", "safe-water-storage", "requires", "storage keeps treated water safe; choosing treatment does not depend on it"),
    ("winter-protected-cultivation", "comms-sensor-network", "benefits-from", F),
    ("ws-design-cad", "ws-workshop-handling-storage", "benefits-from", F),
    ("ws-digital-fabrication", "ws-electronics-repair", "benefits-from", "no basis given"),
    ("ws-machining", "skl-competence-assessment", "benefits-from", F),
    ("ws-machining", "liv-economics", "feedback", "a purchasing note, not a dependency"),
    ("ws-materials-quality", "ws-safe-workspace", "requires", T),
    ("ws-metrology", "ws-safe-workspace", "requires", T),
    ("ws-safe-workspace", "infra-site-access-routes", "benefits-from", F),
]
ADD = [
    {"capability": "con-essential-inventories", "requires": "con-service-criticality", "kind": "requires",
     "note": f"Stocks cover the essential services (carried from con-recovery-priorities, merged {DAY}).",
     "state": "INFERRED", "source": "", "locator": "", "any_group": "", "condition": "", "phase": ""},
    {"capability": "con-fallback-supply", "requires": "con-service-criticality", "kind": "requires",
     "note": f"Fallbacks serve the essential services (carried from con-recovery-priorities, merged {DAY}).",
     "state": "INFERRED", "source": "", "locator": "", "any_group": "", "condition": "", "phase": ""},
    {"capability": "liv-economics", "requires": "liv-proposition", "kind": "requires",
     "note": f"Costs are worked out for a chosen product (carried from liv-capacity-costing, merged {DAY}).",
     "state": "INFERRED", "source": "", "locator": "", "any_group": "", "condition": "", "phase": ""},
    "REVERSED",  # shel-insulation-airtightness requires shel-ventilation-moisture, from the reversed edge
]
CONDITIONS = [
    ("shr-checkout-return", "shr-competence-check", "requires", "the item is hazardous to use"),
    ("space-heating-cold-climate", "safety-fire-co-alarms", "requires", "fuel is burned for heat"),
    ("ws-polymer-recycling", "ws-metal-fabrication-welding", "requires", "the machines are built locally"),
]


def edges(g):
    return {(d["capability"], d["requires"], d["kind"]): d for d in g["dependencies"]}


def plan(g):
    e = edges(g)
    problems = [f"missing edge {k}" for k in [r[:3] for r in REMOVE] + [c[:3] for c in CONDITIONS] if k not in e]
    old = e.get(("shel-ventilation-moisture", "shel-insulation-airtightness", "benefits-from"))
    add = []
    for a in ADD:
        if a == "REVERSED":
            if old:
                add.append({**{k: old.get(k) or "" for k in DEP_FIELDS},
                            "capability": "shel-insulation-airtightness", "requires": "shel-ventilation-moisture",
                            "kind": "requires", "condition": "the envelope is made airtight",
                            "note": "An airtight envelope needs mechanical ventilation; sealing without it "
                                    "raises damp and radon (reversed from the edge recorded the other way "
                                    f"round, {DAY})."})
            continue
        if (a["capability"], a["requires"], a["kind"]) in e:
            problems.append(f"edge exists {a['capability']} -> {a['requires']}")
        add.append(a)
    cond = [{**{k: e[c[:3]].get(k) or "" for k in DEP_FIELDS}, "condition": c[3]} for c in CONDITIONS if c[:3] in e]
    return add, cond, problems


def edge_ids(api, codes):
    ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    out = {}
    for code in sorted(set(codes)):
        for x in call(api, "GET", f"/graph/capabilities/{ids[code]}")["requires"]:
            out[(x["capability"], x["requires"], x["kind"])] = (x["id"], x["status"])
    return out


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    add, cond, problems = plan(g)
    print("revision", g["graph_revision"], "| edges", len(g["dependencies"]), "| remove", len(REMOVE),
          "| add", len(add), "| conditions", len(cond))
    if "--show" in argv:
        names = {c["code"]: c["name"] for c in g["capabilities"]}
        for c, r, k, why in REMOVE:
            print(f"- {names.get(c)} --{k}--> {names.get(r)}: {why}")
        for a in add:
            print(f"+ {names.get(a['capability'])} --{a['kind']}--> {names.get(a['requires'])} [{a['condition']}]")
        for c in cond:
            print(f"~ {names.get(c['capability'])} --{c['kind']}--> {names.get(c['requires'])} only if {c['condition']}")
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    r = call(api, "POST", "/graph/updates", {"origin": "maintainer", "proposed_by": PROPOSER,
                                              "summary": "relationship audit: edges added, conditions set",
                                              "dependencies": add + cond})
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    ids = edge_ids(api, [x[0] for x in REMOVE])
    done = []
    for c, req, kind, why in REMOVE:
        i, status = ids[(c, req, kind)]
        if status == "active":
            call(api, "POST", f"/graph/dependencies/{i}/decision",
                 {"decision": "rejected", "decided_by": BY, "note": why})
            done.append(i)
    json.dump({"update_id": r["update_id"], "rejected": done}, open(os.path.join(out, "done.json"), "w"))
    after = call(api, "GET", "/graph/export?candidates=true")
    json.dump(after, open(os.path.join(out, "after.json"), "w"))
    rv = lambda x: {c["code"]: c["revision"] for c in x["capabilities"]}
    moved = [k for k, v in rv(g).items() if rv(after).get(k) != v]
    print("revision", after["graph_revision"], "| edges", len(after["dependencies"]), "| rejected", len(done),
          "| capability revisions changed:", moved, "| problems", after["problems"])
    return 3 if moved or after["problems"] or r["skipped"] else 0


def rollback(out, api):
    g = json.load(open(os.path.join(out, "pre.json")))
    done = json.load(open(os.path.join(out, "done.json")))
    by = f"{BY} (rollback)"
    for i in done["rejected"]:
        call(api, "POST", f"/graph/dependencies/{i}/decision", {"decision": "approved", "decided_by": by, "note": "rollback"})
    e = edges(g)
    back = [{k: e[c[:3]].get(k) or "" for k in DEP_FIELDS} for c in CONDITIONS]
    call(api, "POST", "/graph/updates", {"origin": "maintainer", "proposed_by": by,
                                          "summary": "rollback: relationship audit conditions", "dependencies": back})
    add, _, _ = plan(g)
    ids = edge_ids(api, [a["capability"] for a in add])
    for a in add:
        k = (a["capability"], a["requires"], a["kind"])
        if k in ids and k not in e:
            call(api, "POST", f"/graph/dependencies/{ids[k][0]}/decision",
                 {"decision": "rejected", "decided_by": by, "note": "rollback"})
    print("rolled back", len(done["rejected"]), "rejections,", len(add), "additions,", len(back), "conditions")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
