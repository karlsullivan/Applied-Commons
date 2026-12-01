"""Capability map: a general-purpose farm workshop - making and repairing
tools, machines and spare parts locally (Fabrication and tools). This is AC's
first acceptance problem (capability-graph.md section 37): compare purchase,
salvage, recondition, modern fabrication, Gingery bootstrap and experimental
open designs. Capabilities are aligned with the production library's proposed
capabilities (CAP01-CAP07, CAP25) so its 837 item stubs can be reconciled.
Writes workshop.json, a candidate GraphUpdate."""
import json

BY = "claude-assistant (prepared for the maintainer, 2026-12-01)"

def S(key, title, uri, family="web", source_type="web", q="medium", auth="unknown", lic="unknown"):
    return dict(key=key, family=family, source_type=source_type, title=title, uri=uri,
                source_quality=q, source_authority=auth, license_original=lic)

def G(key, repo, q="medium", auth="community", lic="unknown"):
    return S(key, repo, f"https://github.com/{repo}", family="git", source_type="git", q=q, auth=auth, lic=lic)

def A(answer, state="SUPPORTED", source=None, locator=""):
    return {"answer": answer, "state": state, "source": source, "locator": locator}

def I(**k):
    k.setdefault("role", "candidate_implementation")
    return k

def cap(code, name, description, purpose, boot, **kw):
    return dict(code=code, name=name, description=description, purpose=purpose, bootstrap_level=boot, **kw)

SOURCES = [
    S("gingery-wikipedia", "David J. Gingery (Wikipedia): Build Your Own Metal Working Shop From Scrap series", "https://en.wikipedia.org/wiki/David_J._Gingery",
      family="wikipedia", source_type="mediawiki", q="medium", auth="community"),
    S("make-all-hail-gingery-2009", "All hail Dave Gingery (Make:, 2009)", "https://makezine.com/article/workshop/all-hail-dave-gingery",
      family="make", q="medium", auth="practitioner"),
    S("gingery-bookstore-series", "Complete Metal Working Shop From Scrap Series (Gingery Publishing)", "https://gingerybookstore.com/MetalWorkingShopFromScrapSeries.html",
      family="gingery-publishing", source_type="book_manual", q="high", auth="established-reference", lic="copyright (sold)"),
    S("connelly-reconditioning-forum-2018", "Thoughts on 'Machine Tool Reconditioning' by Connelly (Hobby-Machinist, 2018)",
      "https://hobby-machinist.com/threads/thoughts-on-machine-tool-reconditioning-by-mr-connelly.70061", family="hobby-machinist", q="low", auth="community"),
    S("weygers-journeytoforever", "Weygers, The Complete Modern Blacksmith (Ten Speed Press, 1997) - Journey to Forever review",
      "https://journeytoforever.org/at_blacksmith.html", family="journeytoforever", source_type="book_manual", q="medium", auth="practitioner"),
    S("linuxcnc-history", "EMC/LinuxCNC history (LinuxCNC documentation)", "https://linuxcnc.org/docs/html/common/emc-history.html",
      family="linuxcnc", source_type="technical_collection", q="high", auth="established-reference"),
    S("ose-gvcs-state-of-completion", "GVCS State of Completion (Open Source Ecology wiki, edited Sept 2026)", "https://wiki.opensourceecology.org/wiki/Soc",
      family="ose", source_type="mediawiki", q="medium", auth="community", lic="CC BY-SA 4.0"),
    S("reprap-wikipedia", "RepRap (Wikipedia)", "https://en.wikipedia.org/wiki/RepRap", family="wikipedia", source_type="mediawiki", q="medium", auth="community"),
    S("precious-plastic-impact-2020", "Precious Plastic Global Impact survey (March 2020)", "https://preciousplastic.com/impact",
      family="precious-plastic", q="medium", auth="practitioner"),
    G("gh-freecad", "FreeCAD/FreeCAD", q="high", lic="LGPL-2.1"),
    G("gh-openscad", "openscad/openscad", q="high", lic="GPL-2.0"),
    G("gh-grbl", "grbl/grbl", q="high", lic="GPL-3.0"),
    G("gh-klipper", "Klipper3d/klipper", q="high", lic="GPL-3.0"),
    G("gh-linuxcnc", "LinuxCNC/linuxcnc", q="high", lic="GPL-2.0"),
    G("gh-maslow4", "MaslowCNC/Maslow_4", lic="GPL-3.0 / CC BY-SA"),
    G("gh-meerk40t", "meerk40t/meerk40t", lic="MIT"),
    G("gh-milo-v2", "MillenniumMachines/Milo-V2.0"),
    G("gh-modulathe", "kachurovskiy/modulathe", lic="MIT"),
    G("gh-openbuilds-control", "OpenBuilds/OpenBuilds-CONTROL", lic="GPL-3.0"),
    G("gh-openocd", "openocd-org/openocd", q="high", lic="GPL-2.0"),
    G("gh-openspare", "OpenSpare/OpenSpare", lic="CERN-OHL-W-2.0"),
    G("gh-smoothieware", "Smoothieware/Smoothieware", lic="GPL-3.0"),
    G("gh-ossi-inverter", "transistorgrab/OSSI", lic="MIT"),
    G("gh-openshredder", "specollective/Open-Shredder", lic="GPL-3.0"),
    G("gh-pellet-extruder", "ebenfarnworth/Universal-Pellet-Extruder-V3-ZQ-version", lic="GPL-3.0"),
    G("gh-plastic-lab", "JinnZ2/open-source-plastic-lab", lic="MIT"),
    G("gh-precious-plastic-kit", "ONEARMY/precious-plastic-kit", lic="CC BY-SA 4.0"),
]

NEED = dict(
    code="local-make-and-repair", category="Fabrication and tools",
    name="Make and repair tools, machines and spare parts locally",
    desired_state="A farm or community can keep its essential equipment working and make the tools, fittings and spare parts it needs, from local and salvaged materials, without waiting on distant suppliers.",
    minimum_threshold="Bootstrap level B1 (AC capability-graph scale): hand tools, a forge or basic welder and a simple workshop sufficient to maintain and repair the equipment that water, food, shelter and energy depend on.",
    baseline_threshold="Bootstrap level B3: a general-purpose machine shop able to make replacement parts to a drawing - turned, milled, drilled, welded and fabricated - plus woodworking, measurement to the tolerances needed, and board-level electronics repair.",
    improved_threshold="Bootstrap level B4: precision work, casting, CNC and digital fabrication, with a growing share of the workshop's own tools made in the workshop.",
    improvements=["salvaged and recycled feedstock (scrap steel, aluminium, plastics)", "machines that can make parts of further machines",
                  "documented, open designs for every part made", "training so skills spread beyond one person"],
    baseline_status="unknown",
    baseline_note="No external standard exists for this need; thresholds use AC's own bootstrap scale (B0-B7) and are an assistant proposal for the maintainer to confirm.",
)

CAPS = [
    cap("ws-hand-tools-fastening", "Hand tools, fastening and finishing", "Hand tools, clamps, fasteners, riveting, gluing, finishing. Production library CAP03 (hand tools, joining finishing).",
        "The base of every repair.", "B0-B5", confidence="high"),
    cap("ws-metal-fabrication-welding", "Metal fabrication: cutting, bending and welding", "Cutting (saw, oxy-fuel, plasma), bending, punching and joining steel by welding and brazing. Production library CAP01 (metal fabrication) and CAP03 (joining).",
        "Frames, brackets, implements and repairs.", "B1-B6", confidence="high", safety_critical=True,
        failure_modes=["burns, arc eye and fume exposure", "fire", "weld failure in load-bearing parts"]),
    cap("ws-machining", "Machining: turning, milling, drilling and grinding", "Machine tools that make precise round and flat parts: lathe, mill, shaper, drill press, grinders. Production library CAP01 (machine tools).",
        "Shafts, bushes, fittings and spare parts to a drawing.", "B2-B5", confidence="high", safety_critical=True,
        failure_modes=["entanglement in rotating chucks", "flying swarf", "inaccuracy from worn ways"]),
    cap("ws-mechanical-maintenance", "Mechanical maintenance and heavy handling", "Bearings, gearboxes, hydraulics, pullers, presses, jacks, hoists and moving loads in the workshop. Production library CAP01 (mechanical maintenance) and CAP32.",
        "Keep pumps, vehicles and machines running.", "B1-B5", confidence="high", safety_critical=True),
    cap("ws-woodworking", "Woodworking and timber conversion", "Sawing, planing, joinery and turning timber, from log to finished part. Production library CAP04.",
        "Buildings, furniture, tool handles, patterns for casting.", "B0-B5", confidence="high"),
    cap("ws-casting-forging", "Casting, forging and heat treatment", "Melting and casting aluminium and other metals, blacksmithing and heat treating tool steel. Production library CAP06.",
        "Make machine parts and tools from scrap.", "B1-B3", confidence="medium", safety_critical=True,
        failure_modes=["molten metal steam explosions from damp moulds", "burns", "carbon monoxide from fuel-fired furnaces"]),
    cap("ws-metrology", "Measurement and quality checking", "Rules, squares, callipers, micrometers, dial indicators, surface plates and gauges. Production library CAP02.",
        "Know a part is right before it is fitted.", "B1-B6", confidence="high",
        uncertainties=["no metrology projects in the catalogue; library has 44 unassessed item stubs"]),
    cap("ws-electronics-repair", "Electronics diagnosis and repair", "Testing, soldering, reflashing and replacing boards in controllers, chargers, pumps and appliances. Production library CAP25.",
        "Keep electronic controls running when parts are not supplied.", "B5-B6", confidence="high"),
    cap("ws-digital-fabrication", "Digital fabrication (3D printing, CNC routing, laser cutting)", "Computer-controlled machines that make parts from CAD: FDM printers, CNC routers and mills, laser cutters, and their controller firmware.",
        "Fast one-off parts, jigs and spares.", "B5-B6", confidence="high", external_dependencies=["electronics, motors and controllers", "filament or sheet stock"]),
    cap("ws-design-cad", "Design and drawing (CAD/CAM)", "Producing drawings and machine code for parts: parametric CAD, CAM.", "Make parts reproducible and shareable.", "B6", confidence="high"),
    cap("ws-polymer-recycling", "Plastic recycling into stock and products", "Shredding, extruding, injection moulding and pressing waste plastic. Production library CAP07.",
        "Turn waste into feedstock and parts.", "B3-B5", confidence="medium", safety_critical=True,
        failure_modes=["toxic fumes from overheated or mixed plastics (esp. PVC)", "shredder entanglement"]),
]

LINKS = [dict(capability=c["code"], need="local-make-and-repair", category="Fabrication and tools",
              relevance="required" if c["code"] in ("ws-hand-tools-fastening", "ws-metal-fabrication-welding", "ws-machining", "ws-mechanical-maintenance", "ws-woodworking", "ws-metrology", "ws-electronics-repair") else "supporting",
              state="INFERRED") for c in CAPS]
LINKS += [dict(capability="ws-polymer-recycling", category="Materials and circularity", relevance="required", state="INFERRED"),
          dict(capability="ws-electronics-repair", category="Instrumentation and control", relevance="supporting", state="INFERRED"),
          dict(capability="ws-woodworking", category="Shelter and thermal comfort", relevance="supporting", state="INFERRED")]

DEPS = [
    dict(capability="ws-machining", requires="ws-metrology", kind="requires", state="SUPPORTED", source="connelly-reconditioning-forum-2018",
         note="Assessing and reconditioning machines needs measuring devices and surface plates."),
    dict(capability="ws-machining", requires="ws-casting-forging", kind="benefits-from", state="SUPPORTED", source="gingery-wikipedia",
         note="Gingery route: the foundry makes the castings for the lathe."),
    dict(capability="ws-casting-forging", requires="ws-woodworking", kind="benefits-from", state="SUPPORTED", source="make-all-hail-gingery-2009",
         note="Castings from wooden patterns."),
    dict(capability="ws-digital-fabrication", requires="ws-design-cad", kind="requires", state="INFERRED"),
    dict(capability="ws-digital-fabrication", requires="ws-electronics-repair", kind="benefits-from", state="INFERRED"),
    dict(capability="ws-metal-fabrication-welding", requires="elec-power-conversion-control", kind="benefits-from", state="INFERRED",
         note="Electric welders need a strong supply or generator."),
    dict(capability="food-farm-tools-self-build", requires="ws-metal-fabrication-welding", kind="requires", state="SUPPORTED", source="atelier-paysan-who",
         note="L'Atelier Paysan courses build tools by metalwork."),
    dict(capability="ws-polymer-recycling", requires="ws-metal-fabrication-welding", kind="requires", state="INFERRED",
         note="Precious Plastic machines are welded steel."),
]

IMPLS = [
    # ---- machining: the six pathways the policy asks to compare
    I(code="mach-purchase-new", capability="ws-machining", name="Purchase new bench lathe, mill and drill press",
      description="Commercial machine tools bought new. No source attached in this update: an industrial commodity, but quality of low-cost imports varies.",
      pathway="purchase", role="baseline", bootstrap_level="B5-B7", evidence_maturity="E5",
      validation={"conventional_alternative": A("This is the conventional route.", state="INFERRED")},
      comparison={"capital": "highest", "skills": "operation only", "time": "immediate", "precision": "good to excellent",
                  "self_reproduction": "none", "supply_chain_dependency": "high"}, licence_class="restricted"),
    I(code="mach-salvage-recondition", capability="ws-machining", name="Salvaged and reconditioned machine tools (hand scraping)",
      description="Buy used or scrap lathes and mills and restore them: assess wear, re-scrape ways flat and parallel (Connelly, 'Machine Tool Reconditioning'); needs surface plates, measuring devices and lifting gear.",
      pathway="recondition", bootstrap_level="B2-B3", evidence_maturity="E4",
      validation={"built_repeatedly": A("Standard practice among machinists; Connelly's book described as the 'bible' on reconditioning and scraping.", source="connelly-reconditioning-forum-2018"),
                  "next_level_evidence": A("A reconditioning record of one Estonian second-hand lathe at the farm.", state="INFERRED")},
      comparison={"capital": "low to moderate", "skills": "scraping, measurement, rigging", "time": "weeks per machine",
                  "precision": "can match or exceed new low-cost machines", "repairability": "high"}, licence_class="restricted"),
    I(code="mach-linuxcnc-retrofit", capability="ws-machining", name="CNC retrofit of old machine tools with LinuxCNC",
      description="Public-domain-origin NIST EMC controller, now LinuxCNC (GPL), used to upgrade mills with dead or obsolete controls; very active (Dec 2026).",
      pathway="recondition", bootstrap_level="B5-B6", evidence_maturity="E5",
      validation={"real_world_operation": A("Developed for and used to retrofit milling machines with dead controls.", source="linuxcnc-history"),
                  "built_repeatedly": A("Large maintained project.", source="gh-linuxcnc")},
      comparison={"skills": "electrical, Linux, servo tuning", "external_dependencies": "PC, interface boards, drives"},
      licence_class="share-alike", project="linuxCNC"),
    I(code="mach-gingery-bootstrap", capability="ws-machining", name="Gingery 'Metal Working Shop From Scrap' (foundry-built lathe, shaper, mill, drill press)",
      description="Seven books in order: charcoal foundry, metal lathe, shaper, milling machine, drill press, dividing head, sheet-metal brake. Aluminium alloys from scrap car parts are sand-cast into machine parts; the lathe helps build itself and the rest.",
      pathway="bootstrap", bootstrap_level="B1-B2", evidence_maturity="E3",
      validation={"built_repeatedly": A("In print for decades; many builder reports, no build count published.", source="make-all-hail-gingery-2009"),
                  "measured_performance": A("No published accuracy data in the sources read.", state="UNKNOWN")},
      comparison={"capital": "very low", "skills": "pattern-making, casting, hand fitting", "time": "months for the full shop",
                  "precision": "limited (aluminium castings)", "self_reproduction": "high: the shop builds its own machines"},
      licence_class="restricted"),
    I(code="mach-modulathe", capability="ws-machining", name="modulathe open desktop lathe", description="125 mm chuck, MT5 spindle with 38 mm bore, linear rails and ball screws, CNC-ready; v1 mostly 3D-printed, v2 mostly concrete cast in printed moulds; MIT.",
      pathway="fabricate", bootstrap_level="B5-B6", evidence_maturity="E1-E2",
      validation={"built": A("Author's builds of two versions; active (June 2026).", source="gh-modulathe")},
      comparison={"capital": "low to moderate", "skills": "3D printing, concrete casting, assembly"}, licence_class="open",
      project="modulathe (open 3D-printed metal lathe)"),
    I(code="mach-milo-v2", capability="ws-machining", name="Millennium Machines Milo V2 desktop CNC mill", description="Open desktop CNC mill (evolved from the OpenBuilds MiniMill); parts kit sold by LDO; electronics in a separate repository.",
      pathway="fabricate", bootstrap_level="B5-B6", evidence_maturity="E2-E3",
      validation={"built_repeatedly": A("Commercial kit with community builds; active (Nov 2026).", source="gh-milo-v2")},
      comparison={"capital": "moderate", "skills": "assembly, CNC setup", "precision": "desktop-mill class"}, licence_class="unknown",
      project="Millennium Machines Milo (open CNC mill)"),
    # ---- metal fabrication
    I(code="fab-commodity-welder", capability="ws-metal-fabrication-welding", name="Purchased MIG/MMA welder, angle grinder and oxy-fuel set",
      description="Commodity welding and cutting kit. No source attached: industrial commodity.", pathway="purchase", role="baseline",
      bootstrap_level="B5-B6", evidence_maturity="E5", validation={"conventional_alternative": A("Conventional route.", state="INFERRED")},
      comparison={"capital": "moderate", "skills": "welding (trainable in weeks)", "external_dependencies": "electricity or gas, consumables"},
      licence_class="restricted"),
    I(code="fab-ose-cnc-torch-table", capability="ws-metal-fabrication-welding", name="OSE CNC torch table", description="Open CNC plasma/torch cutting table from the Global Village Construction Set; development/early-adopter stage.",
      pathway="fabricate", bootstrap_level="B4-B6", evidence_maturity="E1-E2",
      validation={"built": A("Listed at development/early-adopter stage with CAD (2018).", source="ose-gvcs-state-of-completion")}, licence_class="share-alike",
      project="Open Source Ecology - Global Village Construction Set (GVCS)"),
    # ---- casting and forging
    I(code="cast-gingery-charcoal-foundry", capability="ws-casting-forging", name="Gingery charcoal foundry and green-sand casting",
      description="Small charcoal-fired foundry melting silicon-aluminium and zinc alloys from recycled car parts, green-sand moulds from wooden patterns.",
      pathway="bootstrap", bootstrap_level="B1", evidence_maturity="E3",
      validation={"built_repeatedly": A("First book of the widely followed series.", source="gingery-wikipedia")},
      comparison={"capital": "very low", "skills": "pattern-making, moulding, pouring", "materials": "scrap aluminium, sand, clay, charcoal"},
      failure_modes=["steam explosion from damp moulds", "burns"], licence_class="restricted", safety_critical=True),
    I(code="forge-weygers-blacksmithing", capability="ws-casting-forging", name="Blacksmithing and toolmaking from scrap (Weygers)",
      description="'The Complete Modern Blacksmith' (The Making of Tools, The Modern Blacksmith, The Recycling, Use and Repair of Tools): making tools from scrounged and recycled steel.",
      pathway="bootstrap", bootstrap_level="B1", evidence_maturity="E4",
      validation={"built_repeatedly": A("Long-used teaching text; makes tools worth more than the course cost.", source="weygers-journeytoforever")},
      comparison={"capital": "very low", "skills": "forging, heat treatment", "materials": "scrap steel, coal or charcoal"},
      licence_class="restricted", safety_critical=True),
    # ---- woodworking
    I(code="wood-hand-and-power-tools", capability="ws-woodworking", name="Conventional hand and power woodworking tools",
      description="Saws, planes, chisels, router, planer-thicknesser. No source attached: established practice.", pathway="purchase", role="baseline",
      bootstrap_level="B0-B5", evidence_maturity="E5", validation={"conventional_alternative": A("Conventional route.", state="INFERRED")},
      comparison={"capital": "low to moderate", "skills": "carpentry"}, licence_class="open"),
    I(code="wood-maslow4-cnc", capability="ws-woodworking", name="Maslow4 full-sheet CNC router", description="Hand-held router moved by four belts over a 1220 x 2440 mm sheet; GPL-3.0 firmware, CC BY-SA CAD; useful for WikiHouse-type plywood parts (catalogue: parked).",
      pathway="fabricate", bootstrap_level="B5-B6", evidence_maturity="E2-E3",
      validation={"built_repeatedly": A("Active project with sold kits (Nov 2026).", source="gh-maslow4")},
      comparison={"capital": "low for a full-sheet CNC", "precision": "router class"}, licence_class="share-alike", project="Maslow4 CNC router"),
    # ---- electronics
    I(code="elec-openocd", capability="ws-electronics-repair", name="OpenOCD on-chip debugging and flashing", description="JTAG/SWD debug and flashing for ARM and other cores; lets a repairer reflash or debug controllers in pumps, chargers and appliances.",
      pathway="other", bootstrap_level="B6", evidence_maturity="E5", validation={"built_repeatedly": A("Mature maintained project.", source="gh-openocd")},
      comparison={"skills": "embedded electronics"}, licence_class="share-alike", project="OpenOCD (Open On-Chip Debugger)"),
    I(code="elec-openspare", capability="ws-electronics-repair", name="OpenSpare open replacement parts for appliances", description="KiCad replacement control boards and parts for appliances (CERN-OHL-W-2.0); new parts added 2025.",
      pathway="fabricate", bootstrap_level="B6", evidence_maturity="E1-E2", validation={"built": A("Published board designs.", source="gh-openspare")},
      licence_class="share-alike", project="OpenSpare"),
    I(code="elec-ereuse", capability="ws-electronics-repair", name="eReuse device diagnostics and circular IT management", description="Self-booting diagnostic Workbench and DeviceHub traceability for reusing computers (catalogue).",
      pathway="other", bootstrap_level="B6", evidence_maturity="E3", validation={"built": A("Catalogue summary.", state="INFERRED")}, licence_class="unknown",
      project="eReuse.org"),
    # ---- digital fabrication
    I(code="dfab-reprap-prusa", capability="ws-digital-fabrication", name="RepRap / Prusa i3 open FDM printer",
      description="RepRap (2005, Bath, GPL) printed 48% of its own parts excluding fasteners in 2008; Prusa i3 is a descendant; AC build pack exists.",
      pathway="fabricate", role="baseline", bootstrap_level="B6", evidence_maturity="E5",
      validation={"measured_performance": A("Darwin copied all its printed parts (48% of parts) in May 2008.", source="reprap-wikipedia")},
      comparison={"capital": "low", "self_reproduction": "about half of parts", "external_dependencies": "electronics, motors, filament"},
      licence_class="share-alike", project="Prusa / RepRap open-source 3D printers (Prusa i3 / MK series)"),
    I(code="dfab-ose-d3d", capability="ws-digital-fabrication", name="OSE D3D 3D printer", description="GVCS printer at low-volume commercial release; several dozen sold.",
      pathway="fabricate", bootstrap_level="B5-B6", evidence_maturity="E3",
      validation={"built_repeatedly": A("Several dozen sold.", source="ose-gvcs-state-of-completion")}, licence_class="share-alike",
      project="Open Source Ecology - Global Village Construction Set (GVCS)"),
    I(code="dfab-klipper", capability="ws-digital-fabrication", name="Klipper printer firmware", description="Firmware pairing a microcontroller with a small computer; active.",
      pathway="other", bootstrap_level="B6", evidence_maturity="E5", validation={"built_repeatedly": A("Large maintained project.", source="gh-klipper")},
      licence_class="share-alike", project="Klipper"),
    I(code="dfab-grbl", capability="ws-digital-fabrication", name="Grbl CNC controller firmware", description="G-code controller on a plain Arduino for routers and mills; original repository inactive since 2021 (successors such as FluidNC).",
      pathway="other", bootstrap_level="B6", evidence_maturity="E4", validation={"built_repeatedly": A("Widely used; repository inactive since 2021.", source="gh-grbl")},
      licence_class="share-alike", project="Grbl (open-source CNC controller)"),
    I(code="dfab-smoothieware", capability="ws-digital-fabrication", name="Smoothieware CNC controller", description="Modular G-code interpreter for ARM boards (lasers, routers, printers); active.",
      pathway="other", bootstrap_level="B6", evidence_maturity="E3-E4", validation={"built_repeatedly": A("Maintained project (Oct 2026).", source="gh-smoothieware")},
      licence_class="share-alike", project="Smoothieware"),
    I(code="dfab-openbuilds-control", capability="ws-digital-fabrication", name="OpenBuilds CONTROL", description="Open CNC control software for OpenBuilds machines; last update 2025.",
      pathway="other", bootstrap_level="B6", evidence_maturity="E3", validation={"built": A("Released software.", source="gh-openbuilds-control")},
      licence_class="share-alike", project="OpenBuilds CONTROL"),
    I(code="dfab-meerk40t", capability="ws-digital-fabrication", name="MeerK40t laser control", description="Open control software for K40, GRBL and fibre lasers.",
      pathway="other", bootstrap_level="B6", evidence_maturity="E3", validation={"built": A("Maintained (Sept 2026).", source="gh-meerk40t")},
      failure_modes=["laser fumes and fire (needs extraction)"], licence_class="open", project="MeerK40t"),
    I(code="dfab-parol6", capability="ws-digital-fabrication", name="PAROL6 desktop robot arm", description="3D-printed six-axis arm for teaching automation (catalogue: parked).",
      pathway="fabricate", bootstrap_level="B6", evidence_maturity="E2", validation={"built": A("Kits and assembled arms sold (catalogue).", state="INFERRED")},
      licence_class="share-alike", project="PAROL6 desktop robot arm"),
    # ---- design
    I(code="cad-freecad", capability="ws-design-cad", name="FreeCAD parametric CAD/CAM/FEA", description="Mature open parametric modeller with CAM and FEA; active.", pathway="other",
      bootstrap_level="B6", evidence_maturity="E5", validation={"built_repeatedly": A("Large maintained project.", source="gh-freecad")},
      licence_class="share-alike", project="FreeCAD"),
    I(code="cad-openscad", capability="ws-design-cad", name="OpenSCAD programmatic CAD", description="Code-based solid modelling for parametric parts; active.", pathway="other",
      bootstrap_level="B6", evidence_maturity="E5", validation={"built_repeatedly": A("Large maintained project.", source="gh-openscad")},
      licence_class="share-alike", project="OpenSCAD"),
    # ---- plastics
    I(code="plas-precious-plastic", capability="ws-polymer-recycling", name="Precious Plastic machines (shredder, extruder, injection, sheetpress)",
      description="Open machine plans and academy; 'thousands' of machines worldwide (66% self-built); 2020 survey of ~450 workspaces in 102 countries averaged ~835 kg recycled per workspace per year; AC build pack exists.",
      pathway="fabricate", bootstrap_level="B3-B5", evidence_maturity="E4",
      validation={"built_repeatedly": A("Thousands of machines; 102 countries in the 2020 survey.", source="precious-plastic-impact-2020"),
                  "measured_performance": A("Self-reported throughput: ~69 kg/month per workspace.", source="precious-plastic-impact-2020")},
      comparison={"capital": "low to moderate", "skills": "welding, machining, electrical"}, licence_class="share-alike", project="Precious Plastic"),
    I(code="plas-openshredder", capability="ws-polymer-recycling", name="OpenShredder 3D-printable plastic shredder", description="Printable general-purpose shredder; inactive since 2023.",
      pathway="fabricate", bootstrap_level="B6", evidence_maturity="E1", validation={"built": A("Design files.", source="gh-openshredder")},
      licence_class="share-alike", project="OpenShredder (specollective)"),
    I(code="plas-pellet-extruder", capability="ws-polymer-recycling", name="Universal pellet extruder V3 (printer add-on)", description="Printed rework of Mahor's pellet extruder for a CR-10; 2019.",
      pathway="fabricate", bootstrap_level="B6", evidence_maturity="E1", validation={"built": A("Author's rework.", source="gh-pellet-extruder")},
      licence_class="share-alike", project="Universal Pellet Extruder (V3, ZQ version)"),
    I(code="plas-open-source-plastic-lab", capability="ws-polymer-recycling", name="Open Source Plastic Lab (30-day build plan)",
      description="Planning documents for a US$1,800-2,750 off-grid plastics lab incl. pyrolysis and plasma units, built partly from scavenged microwaves; describes itself as 'map, not prescription'; no build evidence.",
      pathway="experimental", bootstrap_level="B3-B6", evidence_maturity="E0",
      validation={"built": A("Plans only.", source="gh-plastic-lab")}, failure_modes=["pyrolysis gas fire and explosion", "microwave high-voltage hazards", "toxic emissions"],
      licence_class="open", safety_critical=True, project="Open Source Plastic Lab"),
    # ---- fabrication-category entries that belong on other maps
    I(code="elec-ossi-inverter", capability="elec-power-conversion-control", name="OSSI Open Source Solar Inverter", description="Inverter from common distributor parts; activity is collecting requirements in the wiki; last update 2024.",
      pathway="experimental", bootstrap_level="B6", evidence_maturity="E0", validation={"built": A("Requirements stage.", source="gh-ossi-inverter")},
      licence_class="open", safety_critical=True, project="OSSI (Open Source Solar Inverter)"),
    I(code="elec-ose-pv-line", capability="elec-solar-pv-generation", name="OSE open PV module assembly line", description="Assembly of purchased cells into modules; US$150k-500k for ~2 MW/year (catalogue summary).",
      pathway="experimental", bootstrap_level="B5-B6", evidence_maturity="E0-E1", validation={"built": A("Catalogue summary; not verified.", state="INFERRED")},
      licence_class="share-alike", project="Open Source Ecology (OSE) Open Source PV Manufacturing Line"),
]

NOT_MAPPED = {
    "RespiraWorks Ventilator": "medical device - belongs in a health map with independent review",
    "Open Source Ecology Universal Rotor": "parked; shared rotary drive (production library CAP31) not mapped yet",
}

update = dict(origin="maintainer", proposed_by=BY,
              summary="Capability map: make and repair tools, machines and spare parts locally (AC first acceptance problem). Eleven workshop capabilities aligned with production-library CAP01-CAP07 and CAP25; machining compared across purchase, salvage/recondition, CNC retrofit, Gingery bootstrap and open designs; fabrication catalogue entries assessed.",
              sources=SOURCES, needs=[NEED], capabilities=CAPS, links=LINKS, dependencies=DEPS, implementations=IMPLS, assessments=[])
json.dump({"update": update, "not_mapped": NOT_MAPPED}, open("workshop.json", "w"), indent=1, ensure_ascii=False)
print(len(CAPS), "capabilities,", len(IMPLS), "implementations")
