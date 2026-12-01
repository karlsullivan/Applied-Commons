"""Catalogue gaps found while building the seven capability maps, shaped for
AC's maintainer endpoints (project-selection.md section 4d):
- "suggest": named projects or approaches the catalogue lacks, for
  POST /projects/suggest (Suggestion: name, summary, source_uris,
  category_id, priority, note). They enter as candidates and are assessed
  like discovered ones.
- "discover": topics with no named candidate, for
  POST /categories/{id}/discover (FocusedDiscovery: focus, note, pick).
Categories are named here and resolved to ids by import_gaps.py.
Sources are the ones already cited in the maps. Writes gaps.json and gaps.csv."""
import csv, json

FILES = ["water.json", "sanitation.json", "energy.json", "shelter.json",
         "food_production.json", "food_storage.json", "workshop.json"]
SRC, IMPL = {}, {}
for f in FILES:
    u = json.load(open(f))["update"]
    SRC.update({s["key"]: s["uri"] for s in u["sources"]})
    IMPL.update({i["code"]: (f, i) for i in u["implementations"]})

def uris(code, extra=()):
    f, i = IMPL[code]
    keys = [a.get("source") for a in i.get("validation", {}).values() if a.get("source")]
    out = []
    for k in list(keys) + list(extra):
        u = SRC.get(k, k)
        if u and u.startswith("http") and u not in out:
            out.append(u)
    assert out, code
    return out[:10]

def summary(code):
    return IMPL[code][1]["description"][:2000]

# (impl code, catalogue name, category, rank, why it matters for a cold-climate farm)
SUGGEST = [
    ("tools-atelier-paysan", "L'Atelier Paysan self-build farm tools", "Fabrication and tools", "high",
     "Only proven open farm-implement programme found; food map's self-build tools capability has no catalogue project."),
    ("mach-salvage-recondition", "Machine tool reconditioning (hand scraping, Connelly)", "Fabrication and tools", "high",
     "Likely the best-value machining route; the catalogue only holds new open designs."),
    ("forge-weygers-blacksmithing", "Blacksmithing and toolmaking from scrap (Weygers)", "Fabrication and tools", "high",
     "Casting and forging capability has no catalogue project."),
    ("mach-gingery-bootstrap", "Gingery metal working shop from scrap", "Fabrication and tools", "medium",
     "The bootstrap pathway AC's policy asks to compare; no catalogue entry."),
    ("shel-frost-protected-shallow-foundation", "Frost-protected shallow foundation (FPSF)", "Shelter and thermal comfort", "high",
     "Cold-climate foundation with no catalogue project; relevant where the water table rules out basements."),
    ("heat-masonry-heater", "Masonry heater (kachelofen / contraflow)", "Shelter and thermal comfort", "high",
     "Wood-fired heating with high thermal mass; cold-climate heating has one catalogue project."),
    ("shel-passive-house-envelope", "Passive House envelope method", "Shelter and thermal comfort", "medium",
     "Insulation and airtightness capability has no catalogue project."),
    ("elec-piggott-axial-flux-turbine", "Piggott axial-flux wind turbine", "Energy", "medium",
     "Most-replicated open small wind design; built and repaired with workshop skills."),
    ("ferm-lactic-fermentation", "Lactic fermentation of vegetables", "Cold chain and storage", "medium",
     "Fermentation and canning capability has no catalogue project."),
    ("can-usda-tested-canning", "USDA tested home canning procedures", "Cold chain and storage", "medium",
     "Safety-critical (botulism); tested procedures should be the reference."),
]

DISCOVER = [
    ("Food and nutrition", "high",
     "Open tools and methods for field crops and soil fertility in cold climates: soil testing, composting, cover crops, green manure, small-scale seeders and cultivators, staple crops (potatoes, grains, legumes) for a short season.",
     "Largest gap in the food map: no catalogue project for field crops or soil fertility."),
    ("Energy", "high",
     "Open, field-proven battery management systems and battery packs for home LiFePO4 storage around 10-20 kWh, including cold-climate charging limits.",
     "Only the Libre Solar BMS C1 prototype is catalogued; home battery storage is a common off-grid need."),
    ("Energy", "medium",
     "Open heat pump designs, controllers and monitoring for space and water heating in cold climates (air-to-water, ground-source, DIY builds and retrofits).",
     "No heat pump project in the catalogue; heat pumps are the main alternative to wood heating."),
    ("Shelter and thermal comfort", "medium",
     "Open low-cost insulation and airtightness methods for timber-frame buildings in cold climates: wood fibre, cellulose, straw, hemp-lime, vapour control, DIY blower-door testing.",
     "Insulation and airtightness capability has no catalogue project."),
    ("Fabrication and tools", "medium",
     "Open measurement and metrology tools: surface plates, calipers, dial indicators, gauge blocks, calibration methods that a small workshop can make or verify.",
     "Measurement capability has no catalogue project; the library has 44 unassessed measurement item stubs."),
    ("Energy", "low",
     "Open solar PV mounting and ground-mount racking designs, including snow and wind loading for northern sites.",
     "Solar generation has no catalogue project; modules are bought, but racking can be built."),
]

suggest = [dict(name=n, summary=summary(c), source_uris=uris(c), category=cat, priority=False,
                note=f"From the capability maps (implementation {c}). {why}", rank=r)
           for c, n, cat, r, why in SUGGEST]
discover = [dict(category=cat, focus=focus, note=why, pick=False, rank=r) for cat, r, focus, why in DISCOVER]
json.dump({"suggest": suggest, "discover": discover}, open("gaps.json", "w"), indent=1, ensure_ascii=False)

with open("gaps.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["rank", "kind", "category", "name or focus", "why", "sources"])
    order = {"high": 0, "medium": 1, "low": 2}
    rows = [(s["rank"], "suggest project", s["category"], s["name"], s["note"].split(". ", 1)[1], " ".join(s["source_uris"])) for s in suggest]
    rows += [(d["rank"], "focused discovery", d["category"], d["focus"], d["note"], "") for d in discover]
    for r in sorted(rows, key=lambda r: (order[r[0]], r[2])):
        w.writerow(r)
print(len(suggest), "suggestions,", len(discover), "focused discoveries")
