#!/usr/bin/env python3
"""Phase 1 of the AC programme (maintainer decision 2026-12-27): the architecture
corrections found by the audit of publication daa77477 and checked against the live
graph. Maintainer graph updates, through the API, as the earlier capability edits:

  maps          13 maps: acceptance rules, node coverage, nodes for the six capabilities
                no map named, thresholds of CM-MOBILITY and CM-AIR. An approved map goes
                back to candidate, is updated and approved again (CM-AIR stays candidate).
  purposes      the required outcome (purpose) of the 23 approved capabilities without
                one, the same way; the three safety-critical ones are approved again only
                with --name-check (the maintainer names the earlier graph-review as their
                independent check, the edit adding only the purpose line).
  domains       a link to a technical domain for every capability without one (needs
                migration 039, the three new domains).
  placeholders  five approved technologies whose text says it is a placeholder go back
                to candidate.
  technologies  secondary capabilities from the review of all 309 technologies, and a
                candidate technology for surface water (the capability's only technology
                drains groundwater).

    phase1.py API [--apply] [--name-check] [--payload FILE] [--cases FILE]
    phase1.py API --rollback BEFORE.json      undo what --apply recorded

Without --apply it prints each change and posts nothing. --payload writes the updates
for validation against the API's own models; --cases writes every map's levels, sets
and coverage, after the corrections, for the regression tests. --apply writes
before.json (the records as they were) beside this file first.
"""
import copy
import json
import os
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BY = "maintainer (Phase 1 architecture closure, 2026-12-27), via Claude Code (claude-opus-5-5)"
NOTE = ("Phase 1 architecture closure (maintainer 2026-12-27), on the audit of publication "
        "daa77477 checked against the live graph")
CAP_KEEP = ("code", "name", "description", "purpose", "requires", "produces",
            "external_dependencies", "self_reproduction_fraction", "resilience", "failure_modes",
            "confidence", "uncertainties", "safety_critical")
NEED_KEEP = ("code", "name", "desired_state", "minimum_threshold", "baseline_threshold",
             "improved_threshold", "improvements", "baseline_status", "baseline_note")
LEVELS = ("minimum", "baseline", "improved")

# ---------------------------------------------------------------- conditions
OWN_LOGS = "own logs are harvested"                     # as CM-TIMBER already says it
RECOVERED_TIMBER = "recovered timber is used"
EROSION = "the assessment finds erosion on a growing area"
URINE = "urine is diverted"
COOL_STORE = "food is held in chilled, frozen or cool humid storage"
OWN_MEAT = "meat or fish from the holding is preserved"
SOIL_GROWN = "part of the food basket is grown in soil"
SLAUGHTER = "animals or fish are slaughtered or dressed on the holding"
OWN_FUEL = "heating fuel is prepared on the premises (firewood, pellets, briquettes, charcoal or biogas)"
OVERHEAT = "the assessment shows a summer overheating risk"
MACHINES = "a motor, generator or alternator is repaired, rewound or built locally"
PRESSURE = "water is pumped, or held or piped under pressure"
CHEMICALS = "finishes, adhesives, lubricants or soaps are made locally"
REUSE_TEXTILES = "worn-out garments or textiles are kept as repair stock or passed on for reuse"


def IF(cond, then):
    return {"if": {"condition": cond, "then": then}}


def top(expr):
    assert isinstance(expr, dict) and list(expr) == ["all"], expr
    return expr["all"]


def make_conditional(expr, code, cond):
    """The top-level ALL with its bare ``code`` made IF[cond](code)."""
    parts = top(expr)
    assert code in parts, (code, parts)
    expr["all"] = [IF(cond, p) if p == code else p for p in parts]


def drop(expr, part):
    parts = top(expr)
    assert part in parts, (part, parts)
    expr["all"] = [p for p in parts if p != part]


def add(expr, part, after=None):
    parts = top(expr)
    assert part not in parts, part
    i = parts.index(after) + 1 if after is not None else len(parts)
    parts.insert(i, part)


def rule(m, level):
    [r] = [r for r in m["rules"] if r["level"] == level]
    return r


def node(m, key=None, capability=None):
    [n] = [n for n in m["nodes"] if (key and n["key"] == key) or
           (capability and n["capability"] == capability)]
    return n


def new_node(m, key, capability, optional, note="", covers=None):
    assert all(n["key"] != key and n["capability"] != capability for n in m["nodes"]), key
    m["nodes"].append({"key": key, "capability": capability, "optional": optional,
                       "note": note, "covers": covers or {}})


def value(metric, basis, condition="", note=""):
    return {"metric": metric, "target": 1.0, "unit": "pass", "compare": "=", "state": "assumed",
            "basis": basis, "source": None, "locator": "", "research": "", "note": note,
            "condition": condition}


# ------------------------------------------------------------------- the maps

def timber(m):
    """Bought and recovered timber need no woodland assessment (timber-supply's own
    definition excludes them); recovered stock is waste-solid-recovery."""
    t = node(m, capability="timber-supply")
    t["optional"] = True
    t["note"] = ("Only where the household's own woodland supplies logs: bought timber is an "
                 "external supply, recovered timber is waste-solid-recovery.")
    new_node(m, "T10", "waste-solid-recovery", True,
             "Recovered timber (demolition, pallets, offcuts) sorted, de-nailed and checked.")
    r = rule(m, "minimum")
    r["label"] = "bought, recovered or own timber"
    make_conditional(r["expr"], "timber-supply", OWN_LOGS)
    add(r["expr"], IF(RECOVERED_TIMBER, "waste-solid-recovery"), after=r["expr"]["all"][0])
    for lv in ("baseline", "improved"):
        e = rule(m, lv)["expr"]
        make_conditional(e, "timber-supply", OWN_LOGS)
        add(e, IF(RECOVERED_TIMBER, "waste-solid-recovery"), after=e["all"][0])


def soil(m):
    """Fertility, cover and structure (soil-nutrient-acidity) is what the baseline and
    improved outcomes are about; the minimum's erosion is stopped by cover and contour."""
    new_node(m, "SOIL02", "soil-nutrient-acidity", False,
             "Fertility, cover and structure: the levels' pH, cover, nutrient balance and "
             "organic matter values.")
    add(rule(m, "minimum")["expr"], IF(EROSION, "soil-nutrient-acidity"))
    for lv in ("baseline", "improved"):
        add(rule(m, lv)["expr"], "soil-nutrient-acidity", after="soil-zone-assessment")


SAN_STREAMS_HELD = ["faeces and urine", "greywater", "animal manure"]


def sanitation(m):
    """A route per stream: each treatment capability serves only the streams it can treat
    (its coverage), so hot composting of clean organics cannot stand in for excreta
    treatment and greywater is treated by greywater treatment."""
    m["sets"].pop("streams-needing-treatment")
    m["sets"]["streams-held"] = {
        "members": list(SAN_STREAMS_HELD),
        "basis": "The streams held in a container, tank or pipe before treatment or removal.",
        "note": ""}
    node(m, capability="san-emptying-conveyance")["covers"] = {"streams-held": list(SAN_STREAMS_HELD)}
    node(m, capability="san-excreta-treatment")["covers"] = {
        "waste-streams": ["faeces and urine", "animal manure"]}
    node(m, capability="san-greywater-treatment")["covers"] = {"waste-streams": ["greywater"]}
    node(m, capability="mat-organic-processing")["covers"] = {
        "waste-streams": ["animal manure", "clean organic waste"]}
    treat = {"per": {"set": "waste-streams", "each": {"any": [
        "san-excreta-treatment", "san-greywater-treatment", "mat-organic-processing"]}}}
    held = {"per": {"set": "streams-held", "each": "san-emptying-conveyance"}}
    base = {"all": ["san-toilet-containment", "san-handwashing", "mnt-fault-response", held, treat,
                    IF(URINE, "san-excreta-treatment")]}
    rule(m, "baseline")["expr"] = base
    rule(m, "baseline")["note"] = ("Each stream by a capability that can treat it; removal off the "
                                   "premises to authorised treatment is a route of that capability.")
    imp = copy.deepcopy(base)
    imp["all"].insert(2, {"any": ["san-excreta-treatment", "mat-organic-processing"]})
    rule(m, "improved")["expr"] = imp


PRESERVE_COVERS = {
    "store-hermetic-dry-storage": ["grains and pulses"],
    "store-root-cellar": ["roots and tubers", "cabbages and hardy vegetables", "apples and pears",
                          "eggs"],
    "off-grid-cold-storage": ["roots and tubers", "cabbages and hardy vegetables", "apples and pears",
                              "berries and soft fruit", "leafy and tender vegetables",
                              "meat and fish", "milk and dairy", "eggs"],
    "store-drying": ["grains and pulses", "apples and pears", "berries and soft fruit",
                     "leafy and tender vegetables", "meat and fish"],
    "store-fermentation-canning": ["roots and tubers", "cabbages and hardy vegetables",
                                   "apples and pears", "berries and soft fruit",
                                   "leafy and tender vegetables", "meat and fish"],
    "food-dairy-processing": ["milk and dairy"],
}


def preserve(m):
    """Each preservation method serves the food classes it suits (its coverage); milk is
    kept by cooling or by making it into dairy foods; meat or fish from the holding is
    slaughtered and dressed before it is stored."""
    for cap, members in PRESERVE_COVERS.items():
        node(m, capability=cap)["covers"] = {"food-basket": list(members)}
    new_node(m, "P15", "food-butchery", True,
             "Slaughter and dressing of the holding's animals or fish before they are stored.")
    for lv in LEVELS:
        e = rule(m, lv)["expr"]
        per = e["all"][0]
        assert "per" in per and per["per"]["set"] == "food-basket", per
        per["per"]["each"]["any"].append("food-dairy-processing")
        add(e, IF(OWN_MEAT, "food-butchery"))


def mobility(m):
    """No substitute means: on-site handling serves loads on the premises, not trips. The
    journeys that left the set with their capabilities on 2026-12-22 come back as demand
    in the criteria: each needs a named means, which may be an external service."""
    node(m, capability="infra-site-access-routes")["covers"] = {"journey-classes": [
        "daily trips (work, school, shopping)", "goods deliveries and collections",
        "bulk and heavy loads"]}
    js = m["sets"]["journey-classes"]
    js["note"] = (js["note"] + " Their demand is in the levels' criteria: health care and "
                  "emergency journeys and regional trips each need a named means (Phase 1, "
                  "2026-12-27).")[:400]
    mn = m["thresholds"]["minimum"]
    [cap] = [v for v in mn["capacity"] if v["metric"].startswith("each essential journey class")]
    cap["metric"] = "each essential journey class has a safe, feasible means in every season"
    cap["note"] = "A gap with a contingency is recorded as a gap: it does not meet the level."
    mn["criteria"].append(value(
        "health care and emergency journeys have a named means, tried in each season (own or "
        "shared vehicle, taxi, public transport or the emergency service)",
        "the minimum outcome: each essential journey, health care included"))
    for lv in ("baseline", "improved"):
        m["thresholds"][lv]["criteria"].append(value(
            "regional trips (appointments, services, rail and bus connections) have a named means",
            "the journeys of 2026-12-22 kept as demand"))


def air(m):
    """The baseline's evidence covers its whole outcome, not radon alone."""
    b = m["thresholds"]["baseline"]
    for metric, cond in (
            ("living spaces with PM2.5 measured through a heating season", ""),
            ("occupied bedrooms with carbon dioxide measured overnight", ""),
            ("work areas where dusty, smoky or fume-producing work is done with the exposure "
             "measured or controlled at source", "dusty, smoky or fume-producing work is done")):
        b["capacity"].append(value(metric, "the baseline outcome", condition=cond))


def thermal(m):
    """Summer overheating is judged by its warm-season temperature, whatever control is
    chosen; insulation is required only where the heat-loss assessment asks for it. Fuel
    prepared on the premises is fuel-production."""
    new_node(m, "H10", "fuel-production", True,
             "Firewood, pellets, briquettes, charcoal or biogas prepared on the premises.")
    for lv in LEVELS:
        e = rule(m, lv)["expr"]
        drop(e, IF(OVERHEAT, "shel-insulation-airtightness"))
        add(e, IF(OWN_FUEL, "fuel-production"), after="space-heating-cold-climate")


def electric(m):
    new_node(m, "E09", "ws-electrical-machines", True,
             "Motors, generators and alternators repaired, rewound or built locally.")
    for lv in ("baseline", "improved"):
        add(rule(m, lv)["expr"], IF(MACHINES, "ws-electrical-machines"))


def water(m):
    """A gravity supply needs no pump and no pressure work."""
    new_node(m, "WA14", "proc-fluid-handling", True,
             "Valves, fittings, seals, tanks and pressure vessels of a pumped or pressurised supply.")
    for lv in LEVELS:
        add(rule(m, lv)["expr"], IF(PRESSURE, "proc-fluid-handling"), after="water-distribution")


def workshop(m):
    new_node(m, "W20", "mat-process-chemicals", True,
             "Finishes, adhesives, lubricants and soaps made locally (candidate capability).")
    add(rule(m, "improved")["expr"], IF(CHEMICALS, "mat-process-chemicals"))


def food(m):
    """Soil obligations hold for the soil-grown part of the basket only; slaughter on the
    holding is food-butchery."""
    for code in ("soil-zone-assessment", "food-soil-preparation"):
        node(m, capability=code)["optional"] = True
    for lv in LEVELS:
        e = rule(m, lv)["expr"]
        make_conditional(e, "soil-zone-assessment", SOIL_GROWN)
        make_conditional(e, "food-soil-preparation", SOIL_GROWN)
    new_node(m, "FD24", "food-butchery", True,
             "Humane slaughter and hygienic dressing of the holding's animals or fish.")
    add(rule(m, "improved")["expr"], IF(SLAUGHTER, "food-butchery"))


def clothing(m):
    """Recovering textiles is one way to keep clothing in repair, not a requirement of it."""
    node(m, capability="waste-solid-recovery")["optional"] = True
    for lv in ("baseline", "improved"):
        make_conditional(rule(m, lv)["expr"], "waste-solid-recovery", REUSE_TEXTILES)


def continuity(m):
    """Each essential service has a fallback (PER), food included: dry stores that need no
    power. Fault response repairs; it is no fallback."""
    node(m, capability="mnt-fault-response")["covers"] = {}
    new_node(m, "CON13", "store-hermetic-dry-storage", True,
             "Dry stores that keep food for the outage without power.",
             covers={"essential-services": ["food"]})
    per = {"per": {"set": "essential-services", "each": {"any": [
        "safe-water-storage", "space-heating-cold-climate", "elec-battery-storage",
        "san-toilet-containment", "store-hermetic-dry-storage"]}}}
    for lv in ("baseline", "improved"):
        add(rule(m, lv)["expr"], copy.deepcopy(per))


MAPS = {"CM-TIMBER": timber, "CM-SOIL": soil, "CM-SANITATION": sanitation,
        "CM-PRESERVE": preserve, "CM-MOBILITY": mobility, "CM-AIR": air, "CM-THERMAL": thermal,
        "CM-ELECTRIC": electric, "CM-WATER": water, "CM-WORKSHOP": workshop, "CM-FOOD": food,
        "CM-CLOTHING": clothing, "CM-CONTINUITY": continuity}

# ---------------------------------------------------------------- purposes
PURPOSES = {
    "env-soil-weather-monitoring": "Local weather recorded, with forecasts, well enough to time "
        "sowing, frost protection, drying and outdoor building work.",
    "food-soil-preparation": "Seedbeds and planting ground ready at the right time for each crop, "
        "with no more tillage than the crop needs.",
    "food-sowing-transplanting": "Each planned crop established at the right time for the crop "
        "calendar, and perennial crops planted, trained and pruned to bear.",
    "infra-site-access-routes": "Paths and tracks safe and usable through the seasons for the "
        "declared traffic, emergency and accessible access included, and earthworks done without "
        "collapse or striking buried services.",
    "infra-site-assessment": "The site's boundaries, rights, utilities, water, levels and ground "
        "conditions surveyed and mapped well enough to plan its works and uses.",
    "infra-surface-water-drainage": "Buildings, routes and growing areas kept free of standing or "
        "eroding surface water, discharged lawfully without downstream harm.",
    "infra-zoning-fencing": "People, animals, activities and assets kept apart or protected as the "
        "site's uses require, within lawful boundaries.",
    "mat-ceramics": "Fired clay ware, tiles, bricks and refractories fit for their use, with "
        "food-contact ware shown safe.",
    "mat-collection-storage": "Materials and stock kept stable, dry, sound and safe to retrieve, "
        "with incompatible materials apart.",
    "mat-stock-preparation": "Raw and recovered materials turned into stock that meets the "
        "specification of its intended use.",
    "mnt-defect-inspection": "Defects found before they cause failure or harm, and equipment that "
        "meets a stopping criterion taken out of use.",
    "mob-onsite-handling": "Loads moved around the site and workshop within rated capacities, "
        "without injury or damage.",
    "shel-moisture-exclusion": "Rain and ground water kept out of the building fabric.",
    "soil-water-management": "Soil moisture kept within each crop's needs through the season, "
        "without waterlogging or drought stress.",
    "soil-zone-assessment": "Each growing area's soil characterised and tested, the results "
        "interpreted for the planned crop and followed over seasons.",
    "timber-drying": "Timber at the moisture content its use requires, measured.",
    "timber-grading": "Each piece of timber identified, graded and allocated to a use it is fit "
        "for, with structural grading where required, and traceable.",
    "timber-harvest-extraction": "Logs felled and extracted under a plan by competent people, "
        "without injury or damage to the stand, ground or routes.",
    "timber-residue-use": "Timber residues reused or used as mulch, bedding, compost or fuel, or "
        "disposed of lawfully, with treated or unknown wood kept out of fuel and food contact.",
    "timber-sawmilling": "Logs converted to rough boards and scantlings of the sizes needed, with "
        "guarded equipment and without injury.",
    "ws-materials-quality": "Materials and parts accepted only once shown to meet the acceptance "
        "criteria of their intended use, with records.",
    "ws-metal-cutting-forming": "Metal parts cut, drilled and formed to the drawing within the "
        "tolerance the job needs.",
    "ws-tool-sharpening": "Cutting tools kept sharp enough for safe, accurate work, or replaced.",
}

# ----------------------------------------------------------------- domains
AG, WS, BC = "Agriculture and food", "Water and sanitation", "Buildings and construction"
DOMAIN_OF = {
    **{c: AG for c in (
        "food-animal-feed", "food-aquaculture", "food-butchery", "food-dairy-processing",
        "food-harvesting", "food-pest-weed-management", "food-seed-commons", "food-small-livestock",
        "food-soil-preparation", "food-soilless-cultivation", "food-sowing-transplanting",
        "off-grid-cold-storage", "soil-nutrient-acidity", "soil-water-management", "store-drying",
        "store-fermentation-canning", "store-hermetic-dry-storage", "store-root-cellar",
        "winter-protected-cultivation")},
    **{c: WS for c in (
        "safe-water-storage", "san-emptying-conveyance", "san-greywater-treatment",
        "san-handwashing", "san-toilet-containment", "water-disinfection", "water-distribution",
        "water-filtration", "water-lifting", "water-treatment-selection", "water-acquisition",
        "san-excreta-treatment")},
    **{c: BC for c in (
        "infra-site-access-routes", "infra-surface-water-drainage", "infra-zoning-fencing",
        "shel-building-energy-design", "shel-frost-safe-foundation", "shel-insulation-airtightness",
        "shel-moisture-exclusion", "shel-structure-envelope", "shel-ventilation-moisture")},
    "clean-cooking": "Energy",
    "clo-knit-weave": "Materials and resource processing",
    "clo-footwear-care": "Manufacturing and fabrication",
    "mat-process-chemicals": "Materials and resource processing",
    "mech-machine-power": "Manufacturing and fabrication",
    "ws-digital-fabrication": "Manufacturing and fabrication",
}
NEW_DOMAINS = (AG, WS, BC)

PLACEHOLDERS = ("harv-root-crop-lifting", "ws-instrument-calibration",
                "feed-milling-mixing-pelleting", "recov-dismantling-sorting-baling",
                "heat-exchangers")

SECONDARY = [
    {"technology": "proc-airlift-pumping", "capability": "water-lifting",
     "note": "An airlift lifts water as it aerates it: it is used to circulate and raise water "
             "in ponds and tanks."},
    {"technology": "drain-subsurface-drains", "capability": "soil-water-management",
     "note": "Field drains lower the water table under growing areas; filed under surface water "
             "until its correction review settles its primary capability."},
    {"technology": "trans-utility-trailer", "capability": "mob-onsite-handling",
     "note": "A tractor or cycle trailer moves loads around the site as well as on the road."},
    {"technology": "elec-axial-flux-alternator", "capability": "elec-local-generation",
     "note": "Built as the generator of a small wind or hydro turbine."},
    {"technology": "plas-thermoplastic-recycling", "capability": "waste-solid-recovery",
     "note": "Sorted waste plastic is the feedstock."},
    {"technology": "centrifugal-pump-magnetic", "capability": "proc-fluid-handling",
     "note": "A sealless pump for process liquids and gases as well as water."},
    {"technology": "comms-lorawan", "capability": "ctrl-condition-monitoring",
     "note": "Carries readings from battery sensors in stores, tanks and fields to the monitor."},
    {"technology": "soil-contour-strip-cropping", "capability": "infra-surface-water-drainage",
     "note": "Slows runoff and traps soil on sloping fields."},
    {"technology": "access-gravel-tracks", "capability": "infra-surface-water-drainage",
     "note": "Crossfall, ditches, culverts and dips shed water off tracks without erosion."},
    {"technology": "moist-gutters-downspouts", "capability": "infra-surface-water-drainage",
     "note": "Roof water led away from the building and the ground graded away from it."},
    {"technology": "earth-tractor-attachments", "capability": "infra-surface-water-drainage",
     "note": "Digs the ditches, swales and ponds that carry and hold surface water."},
    {"technology": "mnt-infrared-thermography", "capability": "shel-building-energy-design",
     "note": "Images heat loss and thermal bridges in a building envelope under a heating load."},
    {"technology": "shel-blower-door-testing", "capability": "shel-insulation-airtightness",
     "note": "Measures whether the airtight layer meets its target."},
    {"technology": "tools-farm-workshop-self-build", "capability": "mnt-fault-response",
     "note": "Farm implements and hand tools repaired and adapted in the same workshop."},
    {"technology": "food-aquaponics-dwc", "capability": "food-aquaculture",
     "note": "Raises fish as well as plants."},
    {"technology": "food-aquaponics-media-bed", "capability": "food-aquaculture",
     "note": "Raises fish as well as plants."},
    {"technology": "food-aquaponics-nft", "capability": "food-aquaculture",
     "note": "Raises fish as well as plants."},
    {"technology": "mat-pulp-moulding", "capability": "waste-solid-recovery",
     "note": "Waste paper and card are the feedstock."},
]
NEW_TECHNOLOGIES = [
    {"code": "drain-swales-diversion", "capability": "infra-surface-water-drainage",
     "name": "Swales, diversion ditches and grassed waterways",
     "description": "Runoff intercepted above buildings, tracks and beds by shallow vegetated "
                    "channels and ditches on a gentle grade and led to a stable, lawful outlet, "
                    "with check dams or stone lining where the flow would scour."},
]


# ----------------------------------------------------------------- the API

def headers():
    with open(os.environ.get("AC_MAINTAINER_TOKEN_FILE", "/etc/ac-maintainer/token")) as f:
        return {"Content-Type": "application/json", "X-AC-Maintainer": f.read().strip()}


def call(api, method, path, body=None, auth=True):
    req = urllib.request.Request(api + path, method=method,
                                 headers=headers() if auth else {"Content-Type": "application/json"},
                                 data=None if body is None else json.dumps(body).encode())
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read().decode())


def get(api, path):
    return call(api, "GET", path, auth=False)


def need_record(n):
    rec = {k: copy.deepcopy(n.get(k)) for k in NEED_KEEP}
    rec["category"] = n["category"]
    rec["map"] = copy.deepcopy(n["map"])
    return rec


def cap_record(c):
    rec = {k: copy.deepcopy(c.get(k)) for k in CAP_KEEP}
    rec["routes"] = [{k: v for k, v in r.items() if v not in (None, "") or k == "name"}
                     for r in c.get("routes") or []]
    rec["bootstrap_level"] = c.get("bootstrap") if c.get("bootstrap") not in (None, "unknown") else None
    return rec


def decide(api, kind, rid, decision, note, check=None):
    body = {"decision": decision, "note": note, "decided_by": BY}
    if check:
        body["independent_check"] = check
    return call(api, "POST", f"/graph/{kind}/{rid}/decision", body)


def post(api, summary, **parts):
    payload = {"origin": "maintainer", "proposed_by": BY, "summary": summary[:2000], **parts}
    r = call(api, "POST", "/graph/updates", payload)
    if r.get("skipped") or r["counts"].get("quarantined"):
        raise RuntimeError(f"update {r.get('update_id')} skipped {r.get('skipped')} "
                           f"counts {r['counts']}")
    return r


# ----------------------------------------------------------------- the plan

def plan(api):
    needs = {}
    for n in get(api, "/graph/needs"):
        full = get(api, f"/graph/needs/{n['id']}")["need"]
        if isinstance(full.get("map"), dict) and full["map"].get("key"):
            needs[full["map"]["key"]] = full
    caps_list = get(api, "/graph/capabilities")
    ids = {c["code"]: c["id"] for c in caps_list}
    g = get(api, "/graph/export?candidates=true")
    cats = {c["name"]: c for c in g["categories"]}
    domains = {c["name"] for c in g["categories"] if c.get("track") == "domain"}
    linked = {l["capability"] for l in g["links"] if l.get("category") in domains | set(NEW_DOMAINS)}
    live = {c["code"]: c for c in g["capabilities"]}
    impls = {i["code"]: i for i in g["implementations"]}

    maps = []
    for key, edit in MAPS.items():
        n = needs[key]
        before = need_record(n)
        after = copy.deepcopy(before)
        edit(after["map"])
        maps.append({"key": key, "id": n["id"], "code": n["code"], "status": n["status"],
                     "before": before, "after": after})

    purposes = []
    for code, purpose in PURPOSES.items():
        c = get(api, f"/graph/capabilities/{ids[code]}")["capability"]
        assert c["status"] == "approved" and not (c.get("purpose") or "").strip(), code
        before = cap_record(c)
        after = copy.deepcopy(before)
        after["purpose"] = purpose
        purposes.append({"code": code, "id": c["id"], "safety_critical": bool(c.get("safety_critical")),
                         "check": c.get("independent_check"), "before": before, "after": after})

    missing = sorted(c for c, v in live.items() if c not in linked and v["status"] != "rejected")
    unmapped = [c for c in missing if c not in DOMAIN_OF]
    assert not unmapped, f"capabilities without a domain and none chosen: {unmapped}"
    links = [{"capability": c, "category": DOMAIN_OF[c], "relevance": "required",
              "note": "Technical domain (Phase 1, 2026-12-27)."} for c in missing]

    placeholders = []
    for code in PLACEHOLDERS:
        i = impls[code]
        assert i["status"] == "approved" and "placeholder" in (i.get("description") or "").lower(), code
        placeholders.append({"code": code, "id": i["id"], "check": i.get("independent_check")})

    techs = []
    pattern = impls["drain-subsurface-drains"]
    for t in NEW_TECHNOLOGIES:
        assert t["code"] not in impls, t["code"]
        techs.append({**t, "kind": "technology", "pathway": pattern.get("pathway") or "other",
                      "role": pattern.get("role") or "candidate_implementation",
                      "licence_class": "unknown"})
    for s in SECONDARY:
        assert s["technology"] in impls and s["capability"] in live, s
    sc = sorted(c for c, v in live.items() if v.get("safety_critical"))
    return {"maps": maps, "purposes": purposes, "links": links, "placeholders": placeholders,
            "technologies": techs, "secondary": SECONDARY, "safety_critical": sc,
            "all_needs": needs, "new_domains_present": all(d in cats for d in NEW_DOMAINS)}


def diff(label, a, b):
    if a != b:
        print(f"== {label}\n-- {json.dumps(a, ensure_ascii=False)[:1500]}\n"
              f"++ {json.dumps(b, ensure_ascii=False)[:1500]}\n")


def show(p):
    for m in p["maps"]:
        a, b = m["before"]["map"], m["after"]["map"]
        print(f"######## {m['key']} ({m['code']}, {m['status']})")
        for r0, r1 in zip(a["rules"], b["rules"]):
            diff(f"{m['key']} rule {r0['level']}", r0, r1)
        diff(f"{m['key']} nodes", a["nodes"], b["nodes"])
        diff(f"{m['key']} sets", a["sets"], b["sets"])
        for lv in LEVELS:
            diff(f"{m['key']} thresholds {lv}", a["thresholds"].get(lv), b["thresholds"].get(lv))
    print("######## purposes")
    for c in p["purposes"]:
        print(f"  {c['code']}{' (safety-critical)' if c['safety_critical'] else ''}: {c['after']['purpose']}")
    print(f"######## domain links: {len(p['links'])}")
    by = {}
    for l in p["links"]:
        by.setdefault(l["category"], []).append(l["capability"])
    for d, cs in sorted(by.items()):
        print(f"  {d} ({len(cs)}): {' '.join(cs)}")
    print("######## back to candidate:", " ".join(x["code"] for x in p["placeholders"]))
    print("######## secondary:", "; ".join(f"{s['technology']} -> {s['capability']}" for s in p["secondary"]))
    print("######## new candidate technologies:", "; ".join(t["code"] for t in p["technologies"]))
    print("new domains in the taxonomy:", p["new_domains_present"])


def cases(p):
    """Every map, corrected where corrected: levels, sets and coverage."""
    after = {m["key"]: m["after"] for m in p["maps"]}
    sc = set(p["safety_critical"])
    out = {}
    for key, n in sorted(p["all_needs"].items()):
        m = (after.get(key) or need_record(n))["map"]
        rules = {r["level"]: r["expr"] for r in m["rules"]}
        out[key] = {
            "levels": {lv: {"rule": rules[lv], "level": m["thresholds"].get(lv) or {}}
                       for lv in LEVELS if lv in rules},
            "sets": {s: v["members"] for s, v in m["sets"].items()},
            "covers": {x["capability"]: x.get("covers") or {} for x in m["nodes"]},
            "safety_critical": sorted({x["capability"] for x in m["nodes"]} & sc)}
    return {"source": "live graph 2026-12-27 with phase1.py's corrections applied (Phase 1, "
                      "maintainer decision 2026-12-27); rules, levels, sets and node coverage "
                      "copied, not computed",
            "maps": out}


def payloads(p):
    return {
        "maps": [{"origin": "maintainer", "proposed_by": BY, "summary": f"{NOTE}: {m['key']}",
                  "needs": [m["after"]]} for m in p["maps"]],
        "purposes": {"origin": "maintainer", "proposed_by": BY,
                     "summary": f"{NOTE}: required outcomes",
                     "capabilities": [c["after"] for c in p["purposes"]]},
        "links": {"origin": "maintainer", "proposed_by": BY, "summary": f"{NOTE}: technical domains",
                  "links": p["links"]},
        "technologies": {"origin": "maintainer", "proposed_by": BY,
                         "summary": f"{NOTE}: surface water technologies, secondary capabilities",
                         "implementations": p["technologies"], "secondary": p["secondary"]}}


def apply(api, p, name_check):
    if not p["new_domains_present"]:
        sys.exit("the new domains are not in the taxonomy: deploy migration 039 first")
    before = {"maps": [{k: m[k] for k in ("key", "id", "code", "status", "before")} for m in p["maps"]],
              "purposes": [{k: c[k] for k in ("code", "id", "check", "before")} for c in p["purposes"]],
              "placeholders": p["placeholders"], "update_ids": []}
    path = os.path.join(HERE, "before.json")
    if os.path.exists(path):
        sys.exit(f"{path} exists: this has been applied once; roll back first")
    with open(path, "w") as f:
        json.dump(before, f, indent=1)

    def keep(r):
        before["update_ids"].append(r["update_id"])
        with open(path, "w") as f:
            json.dump(before, f, indent=1)

    for m in p["maps"]:
        if m["status"] == "approved":
            decide(api, "needs", m["id"], "candidate", f"{NOTE}: reopened for its correction")
        try:
            r = post(api, f"{NOTE}: {m['key']}", needs=[m["after"]])
        except (RuntimeError, urllib.error.HTTPError) as e:
            if m["status"] == "approved":
                decide(api, "needs", m["id"], "approved", f"{NOTE}: correction refused, restored")
            sys.exit(f"{m['key']}: {e}")
        keep(r)
        if m["status"] == "approved":
            decide(api, "needs", m["id"], "approved", f"{NOTE}: corrected")
        print(m["key"], "update", r["update_id"], r["counts"])

    for c in p["purposes"]:
        decide(api, "capabilities", c["id"], "candidate", f"{NOTE}: reopened for its required outcome")
    r = post(api, f"{NOTE}: required outcomes", capabilities=[c["after"] for c in p["purposes"]])
    keep(r)
    print("purposes update", r["update_id"], r["counts"])
    held = []
    for c in p["purposes"]:
        check = None
        if c["safety_critical"]:
            if not name_check:
                held.append(c["code"])
                continue
            check = (f"{c['check']}; this revision adds only its purpose line, from its own "
                     f"description (named by the maintainer, Phase 1 2026-12-27)")[:500]
        decide(api, "capabilities", c["id"], "approved", f"{NOTE}: required outcome added", check)
    if held:
        print("left candidate, waiting for an independent check:", " ".join(held))

    r = post(api, f"{NOTE}: technical domains", links=p["links"])
    keep(r)
    print("domains update", r["update_id"], r["counts"])

    for x in p["placeholders"]:
        decide(api, "implementations", x["id"], "candidate",
               f"{NOTE}: approved while its text says it is a placeholder; developed as a candidate")
    print("back to candidate:", len(p["placeholders"]))

    r = post(api, f"{NOTE}: surface water technologies, secondary capabilities",
             implementations=p["technologies"], secondary=p["secondary"])
    keep(r)
    print("technologies update", r["update_id"], r["counts"])


def rollback(api, path):
    b = json.load(open(path))
    for m in b["maps"]:
        if m["status"] == "approved":
            decide(api, "needs", m["id"], "candidate", f"{NOTE}: rolled back")
        post(api, f"{NOTE}: rolled back: {m['key']}", needs=[m["before"]])
        if m["status"] == "approved":
            decide(api, "needs", m["id"], "approved", f"{NOTE}: rolled back")
        print("restored", m["key"])
    for c in b["purposes"]:
        decide(api, "capabilities", c["id"], "candidate", f"{NOTE}: rolled back")
    post(api, f"{NOTE}: rolled back: required outcomes", capabilities=[c["before"] for c in b["purposes"]])
    for c in b["purposes"]:
        decide(api, "capabilities", c["id"], "approved", f"{NOTE}: rolled back", c["check"])
    for x in b["placeholders"]:
        decide(api, "implementations", x["id"], "approved", f"{NOTE}: rolled back", x["check"])
    impls = {i["code"]: i for i in get(api, "/graph/export?candidates=true")["implementations"]}
    for t in NEW_TECHNOLOGIES:
        if t["code"] in impls:
            decide(api, "implementations", impls[t["code"]]["id"], "rejected", f"{NOTE}: rolled back")
    ids = ", ".join(str(i) for i in b["update_ids"])
    print("restored maps, purposes and placeholders; the new technology rejected. The domain "
          "links and secondary capabilities have no API id; reject them as karl with:\n"
          "docker exec -i ac-postgres sh -c 'psql -U \"$POSTGRES_USER\" -d \"$POSTGRES_DB\"' <<SQL\n"
          f"UPDATE capability_links SET status = 'rejected' WHERE update_id IN ({ids});\n"
          f"UPDATE technology_capabilities SET status = 'rejected' WHERE update_id IN ({ids});\nSQL")


def main(argv):
    api = argv[1]
    if "--rollback" in argv:
        return rollback(api, argv[argv.index("--rollback") + 1])
    p = plan(api)
    show(p)
    if "--payload" in argv:
        with open(argv[argv.index("--payload") + 1], "w") as f:
            json.dump(payloads(p), f, indent=1)
    if "--cases" in argv:
        with open(argv[argv.index("--cases") + 1], "w") as f:
            json.dump(cases(p), f, indent=1, ensure_ascii=False)
    if "--apply" not in argv:
        print("dry run: nothing posted")
        return 0
    apply(api, p, "--name-check" in argv)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
