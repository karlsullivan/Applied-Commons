"""Phase 2 of the controlling instruction (2026-12-15, sections 2.4, 2.5
and 23.3-5): every design resolves to a generic technology, and technology
records carry generic names.

A technology is an implementation with no technology of its own; a design
names the technology it realises (migration 030). New technologies are
candidates. An approved record that changes is reopened and approved again
with its earlier decision kept in the note.

    p2_tech.py API OUT/ [--apply]
    p2_tech.py --rollback OUT/ API"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "cc", os.path.join(HERE, "..", "2026-12-14-capability-approval", "capcorrect.py"))
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
call = cc.call

DAY = "2026-12-16"
BY = "maintainer (phase 2 go-ahead 2026-12-16; applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), phase 2 technologies 2026-12-16"
WHY = "controlling instruction 2026-12-15, sections 2.4 and 2.5"

# code: (capability, name, description, pathway)
NEW_TECH = {
    "cook-rocket-stove": ("clean-cooking", "Rocket cookstove", "Natural-draught stove with an insulated L- or J-shaped combustion chamber: burns sticks hot and clean along a short insulated flame path.", "fabricate"),
    "cook-forced-draft-stove": ("clean-cooking", "Forced-draught cookstove", "A small fan, run from a battery or a thermoelectric generator on the stove, blows air into the fuel bed: cleaner combustion of wood or pellets than natural draught.", "fabricate"),
    "cook-solar-box-cooker": ("clean-cooking", "Box solar cooker", "Insulated glazed box with reflectors that traps sunlight to cook or pasteurise; needs clear sun and several hours.", "fabricate"),
    "comms-lora-mesh": ("comms-offgrid-messaging", "LoRa mesh messaging", "Low-power LoRa radios relay short text messages node to node without mobile networks or internet; low data rates, kilometres per hop.", "other"),
    "comms-phone-mesh": ("comms-offgrid-messaging", "Smartphone Wi-Fi mesh messaging", "Phones relay messages and calls to each other over Wi-Fi without network infrastructure; tens to a few hundred metres per hop.", "other"),
    "comms-offline-content": ("comms-offline-knowledge", "Offline reference libraries", "Compressed copies of reference sites (encyclopaedias, medical and technical wikis) stored on a phone, computer or local server and read without a connection.", "other"),
    "comms-offline-maps": ("comms-offline-knowledge", "Offline maps and navigation", "Vector map data downloaded in advance and used for search and routing without a connection.", "other"),
    "comms-lorawan": ("comms-sensor-network", "LoRaWAN sensor networking", "Battery sensors send small readings by LoRa radio to a gateway, which forwards them to a network server; kilometres of range, years of battery life.", "other"),
    "net-wifi-mesh": ("comms-site-network", "Wi-Fi mesh networking", "Routers link to each other by Wi-Fi and route traffic among themselves, so one connection serves a site without cabling.", "other"),
    "env-weather-station": ("env-soil-weather-monitoring", "Automatic weather station", "Sensors for temperature, humidity, rain, wind and pressure, logged on site for frost, drying and field-work decisions.", "fabricate"),
    "env-weather-forecast-data": ("env-soil-weather-monitoring", "Weather forecast data", "Forecasts from national and global weather models, fetched in advance for frost, snow and storm planning.", "other"),
    "exc-online-ordering": ("exc-demand-aggregation", "Online ordering platforms", "Web shops where several buyers order against one supplier's list, collated into one delivery.", "other"),
    "exc-prepaid-tokens": ("exc-settlement", "Prepaid token metering", "Payment encoded as a code typed into a meter or appliance, unlocking a set amount of use without a network connection.", "other"),
    "food-seed-saving": ("food-seed-commons", "Open-pollinated seed saving", "Growing open-pollinated varieties with enough plants and isolation to keep them true, selecting parents, then harvesting, drying, cleaning and storing the seed.", "practice"),
    "poultry-mobile-housing": ("food-small-livestock", "Mobile poultry housing", "A coop on wheels or skids moved across pasture, so birds reach fresh ground and manure is spread.", "fabricate"),
    "mat-pulp-moulding": ("mat-stock-preparation", "Moulded pulp forming", "Waste paper and card pulped in water, pressed in moulds and dried into trays, pots and packaging.", "fabricate"),
    "fa-first-aid-practice": ("health-first-aid", "First aid practice", "Assessing a casualty, keeping the airway open, CPR, controlling bleeding, and treating burns, fractures and shock until help arrives.", "practice"),
    "cold-vapour-compression": ("off-grid-cold-storage", "Vapour-compression refrigeration", "A compressor circulates refrigerant between an evaporator in the store and a condenser outside: the ordinary fridge, freezer and cold room.", "purchase"),
    "cold-thermoelectric": ("off-grid-cold-storage", "Thermoelectric (Peltier) cooling", "Solid-state Peltier modules pump heat when current flows; no refrigerant circuit, but far less efficient than vapour compression.", "fabricate"),
    "cold-absorption": ("off-grid-cold-storage", "Absorption refrigeration", "Heat from gas, kerosene or the sun drives an ammonia-water or similar cycle without a compressor; silent, less efficient than vapour compression.", "other"),
    "water-insulated-cistern": ("safe-water-storage", "Buried or insulated cistern", "A closed tank buried below frost depth or insulated, so stored water neither freezes nor warms.", "fabricate"),
    "san-simplified-sewer": ("san-emptying-conveyance", "Simplified sewerage", "Small-diameter sewers laid shallow at flat gradients, often through plots, collecting from several households.", "fabricate"),
    "san-anaerobic-digestion": ("san-excreta-treatment", "Anaerobic digestion (biogas)", "Excreta and organic waste broken down without air in a sealed digester, giving biogas and a digestate that still needs treatment before use.", "fabricate"),
    "san-vermicomposting-toilet": ("san-toilet-containment", "Vermicomposting toilet", "Worms digest faeces in a ventilated chamber and reduce their volume; the residue is still handled as faecal material.", "fabricate"),
    "shel-energy-simulation": ("shel-building-energy-design", "Building energy simulation", "Software models of a building's heat flows, ventilation and plant over a year, used to compare designs before building.", "other"),
    "shel-bamboo-construction": ("shel-structure-envelope", "Bamboo frame and shear-wall construction", "Bamboo poles or engineered bamboo framing with infill or rendered shear walls.", "fabricate"),
    "shel-earthbag-construction": ("shel-structure-envelope", "Earthbag construction", "Woven bags filled with earth, gravel or insulating fill, laid in courses with barbed wire between; walls or corbelled domes.", "practice"),
    "shel-straw-bale-walls": ("shel-structure-envelope", "Straw-bale wall construction", "Load-bearing or infill walls of baled straw, plastered both sides; highly insulating while kept dry.", "practice"),
    "shel-modular-timber-panels": ("shel-structure-envelope", "Modular timber panel construction", "Prefabricated insulated timber wall, floor and roof panels on a module grid, assembled on site.", "fabricate"),
    "air-fan-filter": ("shel-indoor-air-cleaning", "Fan-driven filter air cleaner", "A fan draws room air through HEPA or MERV-13 filters, removing smoke and fine particles.", "fabricate"),
    "ctrl-building-automation": ("shel-indoor-climate-control", "Building monitoring and automatic control", "Sensors, relays and controllers that log conditions and switch heating, ventilation and humidity control to set points.", "other"),
    "ctrl-air-quality-monitoring": ("shel-indoor-climate-control", "Indoor air-quality monitoring", "Sensors for particulates, carbon dioxide, VOCs, temperature and humidity that show when to ventilate or clean the air.", "fabricate"),
    "vent-heat-recovery": ("shel-ventilation-moisture", "Balanced ventilation with heat recovery (HRV/ERV)", "Supply and extract fans move equal airflows through a heat exchanger that warms incoming air with outgoing air; ERV cores also return moisture.", "purchase"),
    "heat-ground-source-heat-pump": ("space-heating-cold-climate", "Ground-source heat pump", "A heat pump drawing heat from ground loops or boreholes: steadier output than air-source in deep cold, at higher installation cost.", "purchase"),
    "heat-rocket-mass-heater": ("space-heating-cold-climate", "Rocket mass heater", "A J-tube combustion unit whose exhaust runs through a masonry or cob bench that stores the heat and releases it slowly.", "fabricate"),
    "mon-temp-logging": ("store-cold-chain-monitoring", "Temperature and humidity logging with alarms", "Sensors in a store log temperature and humidity and raise an alarm when readings leave the safe band.", "fabricate"),
    "dry-solar-drying": ("store-drying", "Solar food drying", "Sun-heated air passes over food on trays, in a glazed cabinet or from a separate collector, moved by chimney draught or fans.", "fabricate"),
    "store-hermetic-storage": ("store-hermetic-dry-storage", "Hermetic storage", "Dry grain sealed in airtight bags or containers; insects use up the oxygen and die.", "purchase"),
    "track-gnss-tracking": ("trans-asset-tracking", "GNSS position tracking", "Satellite-positioning receivers on vehicles or equipment report their location over mobile or LoRa links.", "other"),
    "cargo-cycles": ("trans-light-cargo", "Cargo cycles", "Bikes and trikes with a load platform or box, pedalled or electrically assisted, for short trips with loads.", "fabricate"),
    "snow-tracked-vehicles": ("trans-snow-travel", "Tracked snow vehicles", "Snowmobiles and tracked ATVs carrying people and loads over snow off cleared roads.", "purchase"),
    "water-reciprocating-handpump": ("water-lifting", "Reciprocating hand pump", "A lever or wheel drives a piston in a cylinder below water level, lifting water up the rising main.", "fabricate"),
    "water-quality-sensing": ("water-quality-testing", "Electronic water-quality sensing", "Probes and electronics measuring pH, conductivity, temperature or turbidity, read by hand or logged.", "fabricate"),
    "water-tank-level-sensing": ("water-system-monitoring", "Tank level sensing", "Ultrasonic, pressure or float sensors reporting how much water a tank holds.", "fabricate"),
    "grow-passive-solar-greenhouse": ("winter-protected-cultivation", "Passive solar greenhouse with thermal storage", "A glazed sun-facing side, insulated back and thermal mass or ground storage keep the greenhouse above freezing with little added heat.", "fabricate"),
    "grow-walipini": ("winter-protected-cultivation", "Walipini (earth-sheltered pit greenhouse)", "A greenhouse dug into the ground with a sloped glazed roof facing the sun; the surrounding earth damps temperature swings.", "practice"),
    "ws-sand-casting": ("ws-casting-forging", "Sand casting", "Molten metal poured into moulds of bonded sand formed around a pattern.", "bootstrap"),
    "ws-blacksmithing": ("ws-casting-forging", "Blacksmithing", "Shaping hot steel by hand on an anvil: drawing, upsetting, punching, forge welding and heat treatment.", "practice"),
    "ws-electronics-diagnosis": ("ws-electronics-repair", "Electronic fault diagnosis and reprogramming", "Measuring, debugging and reflashing electronic devices to find and fix faults.", "other"),
    "ws-replacement-boards": ("ws-electronics-repair", "Replacement circuit boards", "Open schematics and board files for replacement control boards, made by a board service or locally and fitted in place of failed originals.", "fabricate"),
    "plas-thermoplastic-recycling": ("ws-polymer-recycling", "Thermoplastic recycling", "Sorted thermoplastics shredded, then melted and formed by extrusion, injection moulding or sheet pressing.", "fabricate"),
}

# Technology records renamed to generic names.
RENAME = {
    "warn-ee-alarm": "Public warning reception (SMS, sirens and broadcast)",
    "net-starlink": "Low-earth-orbit satellite internet",
    "trac-used-tractor": "Compact tractor with front loader",
    "trac-compact-excavator": "Compact excavator (about 1 t)",
    "mech-electric-motors": "Electric motors",
    "shel-passive-house-envelope": "Passive House envelope (superinsulation, airtightness, heat-recovery ventilation)",
    "can-usda-tested-canning": "Home canning to tested procedures",
}

# design: technology it realises.
DESIGN = {
    "cook-apeli-stove": "cook-forced-draft-stove", "cook-ose-teg-stove": "cook-forced-draft-stove",
    "cook-aprovecho-rocket-stove": "cook-rocket-stove", "cook-ose-rocket-stove": "cook-rocket-stove",
    "cook-diy-solar-cooker": "cook-solar-box-cooker",
    "mesh-meshtastic": "comms-lora-mesh", "mesh-serval": "comms-phone-mesh",
    "off-kiwix": "comms-offline-content", "ref-wikimed-kiwix": "comms-offline-content",
    "off-organic-maps": "comms-offline-maps", "off-osmand": "comms-offline-maps",
    "off-open-meteo": "env-weather-forecast-data",
    "lora-ttn": "comms-lorawan", "net-libremesh": "net-wifi-mesh",
    "info-open-food-network": "exc-online-ordering", "elec-openpaygo-token": "exc-prepaid-tokens",
    "trac-nortracktor": "trac-used-tractor", "trac-ose-lifetrac": "trac-used-tractor",
    "seed-ossi-pledge": "food-seed-saving",
    "poultry-atelier-paysan-house": "poultry-mobile-housing", "poultry-farmhack-mobile-coop": "poultry-mobile-housing",
    "food-pulp-it-seedling-pots": "mat-pulp-moulding", "waste-pulp-it-pressed-pulp": "mat-pulp-moulding",
    "fa-ifrc-course": "fa-first-aid-practice", "fa-kit-purchased": "fa-first-aid-practice",
    "ref-where-there-is-no-doctor": "fa-first-aid-practice",
    "cold-efa-low-carbon-cold-room": "cold-vapour-compression", "cold-farmfreeze-hub": "cold-vapour-compression",
    "cold-smartfridge-esphome": "cold-vapour-compression", "cold-solar-cold-rooms-handbook": "cold-vapour-compression",
    "design-tespy": "cold-vapour-compression",
    "cold-peltier-fridge": "cold-thermoelectric", "cold-solar-absorption-fridge": "cold-absorption",
    "water-ahfc-cold-cistern": "water-insulated-cistern",
    "san-redbasica-sewer-design": "san-simplified-sewer",
    "san-bioreactor-uddt-ghe": "san-thermophilic-composting",
    "san-creativenergie-biogas": "san-anaerobic-digestion", "san-goscommons-biodigester": "san-anaerobic-digestion",
    "san-seattle-makers-handwashing-station": "san-handwashing-facility-basic",
    "san-composting-marine-toilet": "san-composting-chamber", "san-diy-composting-toilet-gelfond": "san-composting-chamber",
    "san-eco-libre-treasure-tower": "san-composting-chamber", "san-mobile-kompoletten": "san-composting-chamber",
    "san-mofga-common-throne": "san-composting-chamber", "san-scaffolding-composting-toilets": "san-composting-chamber",
    "san-unhcr-d406-uddt": "san-uddt-dehydration-vaults", "san-vermiculture-eco-toilet": "san-vermicomposting-toilet",
    "design-energyplus": "shel-energy-simulation", "design-openstudio": "shel-energy-simulation",
    "air-corsi-rosenthal-box": "air-fan-filter", "air-kels316": "air-fan-filter", "air-nukit": "air-fan-filter",
    "ctrl-climaduino": "ctrl-building-automation", "ctrl-openhvac": "ctrl-building-automation",
    "ctrl-esphome": "ctrl-building-automation", "ctrl-tasmota": "ctrl-building-automation",
    "ctrl-home-assistant": "ctrl-building-automation",
    "ctrl-halo": "ctrl-air-quality-monitoring", "ctrl-project-aura": "ctrl-air-quality-monitoring",
    "ctrl-sniffer": "ctrl-air-quality-monitoring",
    "ctrl-open-weather-station": "env-weather-station",
    "shel-bamboo-cbsw-base-bahay": "shel-bamboo-construction", "shel-bamboo-house-city-univ": "shel-bamboo-construction",
    "shel-earthbag-dome": "shel-earthbag-construction", "shel-earthbag-insulated-fill": "shel-earthbag-construction",
    "shel-open-building-institute": "shel-modular-timber-panels",
    "shel-ose-strawbale-house": "shel-straw-bale-walls", "shel-straw-bale-cold-climate": "shel-straw-bale-walls",
    "vent-commercial-hrv-erv": "vent-heat-recovery", "vent-diy-hrv-saskatchewan": "vent-heat-recovery",
    "vent-open-air-controls": "vent-heat-recovery", "vent-openerv-tw4": "vent-heat-recovery",
    "vent-phico-double-flow": "vent-heat-recovery",
    "heat-ghedesigner": "heat-ground-source-heat-pump", "heat-rocket-mass-heater-ose": "heat-rocket-mass-heater",
    "mon-cellar-monitoring-arduino": "mon-temp-logging", "mon-cellarwarden": "mon-temp-logging",
    "mon-fridgetroll": "mon-temp-logging", "mon-msupply-cold-chain": "mon-temp-logging",
    "mon-oceanremote": "mon-temp-logging", "mon-tekonline-vaccine-fridge": "mon-temp-logging",
    "dry-ucdavis-chimney-dryer": "dry-solar-drying",
    "grain-pics-bags": "store-hermetic-storage", "grain-ehgs-app": "store-hermetic-storage",
    "track-traccar": "track-gnss-tracking",
    "cargo-flattrike": "cargo-cycles", "cargo-oho-trike": "cargo-cycles", "cargo-upcycled-longjohn": "cargo-cycles",
    "cargo-xtracycle": "cargo-cycles", "cargo-xyz": "cargo-cycles",
    "snow-uaf-nanook-ev": "snow-tracked-vehicles", "snow-used-snowmobile": "snow-tracked-vehicles",
    "water-first-flush-68mm-print": "rainwater-harvesting-ferrocement",
    "afridev-hand-pump": "water-reciprocating-handpump",
    "water-knowflow-meter": "water-quality-sensing", "water-esp32-level-sensor": "water-tank-level-sensing",
    "grow-arctic-ilua": "grow-passive-solar-greenhouse", "grow-thermos-greenhouse": "grow-passive-solar-greenhouse",
    "grow-umn-deep-winter-greenhouse": "grow-passive-solar-greenhouse",
    "grow-onecommunity-aquapini": "grow-walipini", "grow-walipini-benson": "grow-walipini",
    "cast-gingery-charcoal-foundry": "ws-sand-casting", "forge-weygers-blacksmithing": "ws-blacksmithing",
    "elec-openspare": "ws-replacement-boards", "elec-ereuse": "ws-electronics-diagnosis", "elec-openocd": "ws-electronics-diagnosis",
    "plas-open-source-plastic-lab": "plas-thermoplastic-recycling", "plas-openshredder": "plas-thermoplastic-recycling",
    "plas-pellet-extruder": "plas-thermoplastic-recycling", "plas-precious-plastic": "plas-thermoplastic-recycling",
}

# Designs that move with their technology to another capability.
MOVE = {"off-open-meteo": "env-soil-weather-monitoring", "ctrl-open-weather-station": "env-soil-weather-monitoring"}

# Designs pointing at a merged catalogue project: the project it was merged into.
PROJECT_FIX = {"heat-rocket-mass-heater-ose": (326, 256), "elec-opensmartmeter": (325, 133)}

# (capability, route name): the technology the route should name instead of a design.
ROUTES = {("food-seed-commons", "Saved open-pollinated seed"): "food-seed-saving",
          ("food-farm-tools-self-build", "Built and adapted in a farm workshop"): "tools-farm-workshop-self-build"}

REJECT = {
    "dfab-parol6": "A six-axis teaching robot arm: no capability on the maps needs one. Catalogue project 156 stays parked for reassessment.",
    "san-modelica-wastewater": "Models municipal activated-sludge plants (ASM1-3, last released 2015); no AC capability uses activated sludge.",
}


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    caps = {c["code"]: c for c in g["capabilities"]}
    impls = {i["code"]: i for i in g["implementations"]}
    live = {k: v for k, v in impls.items() if v["status"] != "rejected"}
    realised = {i["technology"] for i in live.values() if i.get("technology")}
    problems = []
    for code, (cap, *_rest) in NEW_TECH.items():
        if code in impls:
            problems.append(f"new technology {code} already exists")
        if caps.get(cap, {}).get("status") in (None, "rejected"):
            problems.append(f"{code}: capability {cap} missing or retired")
    for code in list(RENAME) + list(DESIGN) + list(REJECT) + list(PROJECT_FIX):
        if code not in live:
            problems.append(f"{code} not found or rejected")
    for code, tech in DESIGN.items():
        if tech not in NEW_TECH and (tech not in live or live[tech].get("technology")):
            problems.append(f"{code}: {tech} is not a technology")
        if code in realised:
            problems.append(f"{code} is realised by other records, so it cannot become a design")
        if live.get(code, {}).get("technology"):
            problems.append(f"{code} already realises {live[code]['technology']}")
    for code in REJECT:
        if code in realised:
            problems.append(f"{code} is realised by other records")
    for code, (old, new) in PROJECT_FIX.items():
        if live.get(code, {}).get("project_id") != old:
            problems.append(f"{code}: project is not {old}")
    for (cap, name), tech in ROUTES.items():
        if name not in [r["name"] for r in caps.get(cap, {}).get("routes") or []]:
            problems.append(f"{cap}: no route {name!r}")
    for code, cap in MOVE.items():
        if caps.get(cap, {}).get("status") != "approved" and live.get(code, {}).get("status") == "approved":
            problems.append(f"{code}: approved, but {cap} is not")

    # The technologies after the change, and what stays without one.
    after_tech = {}
    for code, i in live.items():
        if code in REJECT or code in DESIGN or i.get("technology"):
            continue
        after_tech[code] = (i["capability"], RENAME.get(code, i["name"]))
    for code, (cap, name, *_r) in NEW_TECH.items():
        after_tech[code] = (cap, name)
    designs = {c: (DESIGN.get(c) or live[c]["technology"]) for c in live
               if c not in REJECT and (c in DESIGN or live[c].get("technology"))}
    users = {}
    for c, t in designs.items():
        users.setdefault(t, []).append(c)
    lines = [f"technologies {len(after_tech)} | designs {len(designs)} | rejected {len(REJECT)}"]
    for code, (cap, name) in sorted(after_tech.items(), key=lambda x: (x[1][0], x[0])):
        mark = "NEW " if code in NEW_TECH else ("REN " if code in RENAME else "    ")
        lines.append(f"{mark}{cap:34} {code:42} {name} [{len(users.get(code, []))}]")
    open(os.path.join(out, "plan.txt"), "w").write("\n".join(lines) + "\n")
    print(lines[0])
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0

    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    changed = set(RENAME) | set(DESIGN) | set(PROJECT_FIX)
    reopened = []
    for code in sorted(changed):
        i = live[code]
        if i["status"] == "approved":
            call(api, "POST", f"/graph/implementations/{i['id']}/decision",
                 {"decision": "candidate", "decided_by": BY,
                  "note": f"Reopened {DAY} for the {WHY} technology links." + cc.previous(i)})
            reopened.append(code)
    route_caps = []
    for cap in sorted({c for c, _ in ROUTES}):
        rec = cc.cap_record(caps[cap])
        for r in rec["routes"]:
            if (cap, r["name"]) in ROUTES:
                r["implementation"] = ROUTES[(cap, r["name"])]
        route_caps.append(rec)
    techs = [{"code": c, "capability": cap, "name": n, "description": d, "pathway": p}
             for c, (cap, n, d, p) in NEW_TECH.items()]
    for code, name in RENAME.items():
        rec = cc.impl_record(live[code], source_keys)
        rec["name"] = name
        techs.append(rec)
    r1 = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER, "summary": f"{WHY}: generic technologies",
        "capabilities": route_caps, "implementations": techs})
    print("update", r1["update_id"], r1["counts"], "| skipped", r1["skipped"])
    recs = []
    for code in sorted(set(DESIGN) | set(PROJECT_FIX)):
        rec = cc.impl_record(live[code], source_keys)
        if code in DESIGN:
            rec["technology"] = DESIGN[code]
        rec["capability"] = MOVE.get(code, rec["capability"])
        if code in PROJECT_FIX:
            rec["project_id"] = PROJECT_FIX[code][1]
        recs.append(rec)
    r2 = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER, "summary": f"{WHY}: designs resolve to technologies",
        "implementations": recs})
    print("update", r2["update_id"], r2["counts"], "| skipped", r2["skipped"])
    for code, note in REJECT.items():
        call(api, "POST", f"/graph/implementations/{live[code]['id']}/decision",
             {"decision": "rejected", "decided_by": BY, "note": (f"{DAY}: {note}" + cc.previous(live[code]))[:2000]})
    refused = []
    for code in reopened:
        i = live[code]
        what = "renamed to a generic name" if code in RENAME else "now names the technology it realises"
        try:
            call(api, "POST", f"/graph/implementations/{i['id']}/decision", {
                "decision": "approved", "decided_by": BY, "independent_check": i.get("independent_check") or "",
                "note": (f"Approved again {DAY}: content unchanged; {what} ({WHY}, updates "
                         f"{r1['update_id']} and {r2['update_id']})." + cc.previous(i))[:2000]})
        except Exception as exc:  # noqa: BLE001
            refused.append((code, str(exc)))
    after = call(api, "GET", "/graph/export?candidates=true")
    json.dump(after, open(os.path.join(out, "after.json"), "w"))
    json.dump({"updates": [r1["update_id"], r2["update_id"]], "reopened": reopened, "refused": refused},
              open(os.path.join(out, "done.json"), "w"), indent=1)
    alive = [i for i in after["implementations"] if i["status"] != "rejected"]
    tech_codes = {i["code"] for i in alive if not i.get("technology")}
    print("revision", after["graph_revision"], "| problems", after["problems"], "| refused", refused,
          "| technologies", len(tech_codes), "| designs", len(alive) - len(tech_codes))
    return 0 if not (r1["skipped"] or r2["skipped"] or refused) else 3


def rollback(out, api):
    g = json.load(open(os.path.join(out, "pre.json")))
    done = json.load(open(os.path.join(out, "done.json")))
    by = BY + " (rollback)"
    caps = {c["code"]: c for c in g["capabilities"]}
    impls = {i["code"]: i for i in g["implementations"]}
    now = {i["code"]: i for i in call(api, "GET", "/graph/export?candidates=true")["implementations"]}
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    restore = set(RENAME) | set(DESIGN) | set(PROJECT_FIX) | set(REJECT)
    for code in sorted(restore):
        if now[code]["status"] != "candidate":
            call(api, "POST", f"/graph/implementations/{now[code]['id']}/decision",
                 {"decision": "candidate", "decided_by": by, "note": "rollback"})
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": by, "summary": f"rollback: {WHY}",
        "capabilities": [cc.cap_record(caps[c]) for c in sorted({c for c, _ in ROUTES})],
        "implementations": [cc.impl_record(impls[c], source_keys) for c in sorted(restore)]})
    print("rollback update", r["update_id"], r["counts"], r["skipped"])
    for code in sorted(restore):
        i = impls[code]
        if i["status"] in ("approved", "rejected"):
            call(api, "POST", f"/graph/implementations/{now[code]['id']}/decision",
                 {"decision": i["status"], "decided_by": i["decided_by"], "note": i.get("decision_note") or "",
                  "independent_check": i.get("independent_check") or ""})
    for code in NEW_TECH:
        if code in now:
            call(api, "POST", f"/graph/implementations/{now[code]['id']}/decision",
                 {"decision": "rejected", "decided_by": by, "note": "rollback of phase 2 technologies"})
    print("done; updates rolled back:", done.get("updates"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
