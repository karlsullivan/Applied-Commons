"""Phase 2 of the controlling instruction (2026-12-15, section 5): the
means-of-production library's equipment items resolve to the graph's
technologies where one exists. Each link is a candidate (a name match,
not a review); an item no rule matches stays an unassessed research
candidate under its graph capability.

    p2_library.py API OUT/ [--apply]"""
import json
import os
import re
import sys
import urllib.request

DAY = "2026-12-16"
BY = "Claude Code (claude-opus-5-5), phase 2 library integration 2026-12-16"
BASIS = "Item name matches the technology (phase 2 rule {n}, {day}); not reviewed."

# (pattern on the item name, technology code, categories the rule is limited to or None)
RULES = [
    (r"\bcnc (mill|lathe)|machining cent", "ws-cnc-machining", None),
    (r"\b(metal )?lathe\b|milling machine|\bmill(ing)? (drill|vice)|drill press|pillar drill|\bshaper\b|"
     r"surface grinder|dividing head|rotary table|machine vice|collet chuck|four jaw chuck|steady rest|"
     r"tailstock|boring bar|knurling|parting tool|threading gears", "ws-manual-machining",
     {"machine_tools", "metal_fabrication", "production_foundations", "metrology_layout"}),
    (r"cnc router|cnc routing", "ws-cnc-routing", None),
    (r"laser (cutter|engraver|cutting)", "ws-laser-cutting", None),
    (r"3d printer|fdm|filament (printer|dryer)", "ws-fdm-printing", None),
    (r"plasma cutter|torch table", "ws-cnc-plasma-cutting", None),
    (r"\bmig\b|gmaw", "fab-commodity-welder", None),
    (r"stick welder|\bmma\b|arc welder", "ws-mma-welding", None),
    (r"oxy.?(fuel|acetylene|propane)|gas welding|brazing torch", "ws-oxy-fuel-welding", None),
    (r"^(?!.*glass)(.*crucible|.*melting furnace|.*foundry|.*remelting)|mould box|moulding flask|"
     r"pouring shank|green sand|sand muller", "ws-sand-casting", None),
    (r"\banvil\b|\bforge\b|blacksmith|swage block", "ws-blacksmithing", None),
    (r"solar (pv|photovoltaic|panel|module|array)|photovoltaic", "elec-solar-pv-generation", None),
    (r"\bbattery (bank|energy|storage|management)|charge controller|inverter off grid|\bbms\b",
     "elec-battery-system", None),
    (r"wind turbine", "elec-small-wind-generation", None),
    (r"hydro turbine|micro.?hydro|pico.?hydro|pelton|turgo", "elec-micro-hydro-generation", None),
    (r"(diesel|petrol|gasoline|engine) generator|genset", "elec-engine-generation", None),
    (r"gasifier", "elec-biomass-power", None),
    (r"energy (meter|monitor)|power meter|kwh meter", "elec-energy-metering", None),
    (r"hand ?pump|piston pump", "water-reciprocating-handpump", None),
    (r"rope pump", "rope-pump", None),
    (r"solar (water )?pump", "water-solar-pumping", None),
    (r"biosand", "biosand-filter-concrete", None),
    (r"ceramic (pot |water )?filter", "ceramic-pot-filter", None),
    (r"chlorin", "household-chlorination", None),
    (r"rainwater (collection|harvest)", "rainwater-harvesting-ferrocement", None),
    (r"composting toilet", "san-composting-chamber", None),
    (r"urine.?divert", "san-uddt-dehydration-vaults", None),
    (r"^(?!.*(cookstove|stove))(.*biogas|.*anaerobic digest)", "san-anaerobic-digestion", None),
    (r"hand ?washing station", "san-handwashing-facility-basic", None),
    (r"^(?!.*thermometer)(.*cold room|.*\bfreezer\b|.*refrigerator\b|.*\bfridge\b)",
     "cold-vapour-compression", None),
    (r"evaporative cool|zeer", "store-evaporative-cooling", None),
    (r"ice house", "store-ice-and-passive-cold", None),
    (r"solar (food )?dryer|solar dehydrator", "dry-solar-drying", None),
    (r"hermetic", "store-hermetic-storage", None),
    (r"pressure canner|water bath canner|canning", "can-usda-tested-canning", None),
    (r"ferment(ation|ing) (crock|vessel)", "ferm-lactic-fermentation", None),
    (r"heat recovery vent|\bhrv\b|\berv\b", "vent-heat-recovery", None),
    (r"air purifier|hepa", "air-fan-filter", None),
    (r"air quality (monitor|sensor)|co2 monitor|particulate (monitor|sensor)",
     "ctrl-air-quality-monitoring", None),
    (r"weather station", "env-weather-station", None),
    (r"polytunnel|high tunnel|hoop ?house", "grow-high-tunnel", None),
    (r"hydroponic", "food-hydroponics", None),
    (r"aquaponic", "food-aquaponics", None),
    (r"irrigation (controller|timer)", "irrigation-control", None),
    (r"offline knowledge server", "comms-offline-content", None),
    (r"\blora\b", "comms-lora-mesh", None),
    (r"utility tractor|compact tractor|tractor (with|front)", "trac-used-tractor", None),
    (r"excavator|mini digger", "trac-compact-excavator", None),
    (r"cargo (bike|trike|cycle)", "cargo-cycles", None),
    (r"snowmobile|tracked atv", "snow-tracked-vehicles", None),
    (r"electric motor", "mech-electric-motors", None),
    (r"hydraulic power unit", "farm-shared-power-modules", None),
    (r"variable frequency drive|\bvfd\b|motor (controller|drive)", "trans-electric-drive-control", None),
    (r"plastic (shredder|extruder|granulator)|injection mould(ing)? machine|sheet press|polymer sorting",
     "plas-thermoplastic-recycling", None),
    (r"rocket stove", "cook-rocket-stove", None),
    (r"solar (cooker|oven)", "cook-solar-box-cooker", None),
    (r"masonry heater", "heat-masonry-heater", None),
    (r"rocket mass heater", "heat-rocket-mass-heater", None),
    (r"^(?!.*compost).*(temperature|humidity) (data )?logger", "mon-temp-logging", None),
    (r"level sensor|tank level|level sight gauge", "water-tank-level-sensing", None),
    (r"^(?!.*food)(.*\bph meter|.*conductivity meter|tds meter|.*turbidity meter|.*water quality (meter|sensor))",
     "water-quality-sensing", None),
    (r"turbidity tube", "turbidity-tube", None),
    (r"oscilloscope|multimeter|logic analy[sz]er|debug probe|plc programming cable",
     "ws-electronics-diagnosis", None),
    (r".", "wood-hand-and-power-tools", {"woodworking"}),
]


def call(api, method, path, body=None):
    req = urllib.request.Request(api + path, method=method,
                                 data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read().decode())


def main(argv):
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    lib = call(api, "GET", "/library/export")
    g = call(api, "GET", "/graph/export?candidates=true")
    techs = {i["code"]: i for i in g["implementations"]
             if i["status"] != "rejected" and not i.get("technology")}
    problems = [f"rule {n}: {t} is not a technology" for n, (_, t, _c) in enumerate(RULES)
                if t not in techs]
    links, unmatched = [], []
    for item in lib["records"]["items"]:
        p = item["payload"]
        if p.get("item_kind") not in ("equipment", "system", "component", "accessory"):
            continue
        name, cat = item["name"], p.get("category")
        hit = next(((n, t) for n, (pat, t, cats) in enumerate(RULES)
                    if re.search(pat, name, re.I) and (cats is None or cat in cats)), None)
        if hit is None:
            unmatched.append(item)
            continue
        if any(l["target_type"] == "implementation" and l["target_code"] == hit[1]
               for l in item.get("links") or []):
            continue
        links.append({"record": item["key"], "target_type": "implementation", "target": hit[1],
                      "basis": BASIS.format(n=hit[0], day=DAY), "status": "candidate",
                      "decided_by": BY, "_name": name, "_cat": cat})
    by = {}
    for l in links:
        by.setdefault(l["target"], []).append(f"{l['_name']} [{l['_cat']}]")
    lines = [f"links {len(links)} | unmatched {len(unmatched)}"]
    for t, names in sorted(by.items()):
        lines.append(f"{t} ({techs[t]['name'] if t in techs else '?'}): " + "; ".join(names))
    open(os.path.join(out, "plan.txt"), "w").write("\n".join(lines) + "\n")
    json.dump(links, open(os.path.join(out, "links.json"), "w"), indent=1)
    print(lines[0])
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    done = 0
    for l in links:
        call(api, "POST", "/library/links", {k: v for k, v in l.items() if not k.startswith("_")})
        done += 1
    print("links posted", done)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
