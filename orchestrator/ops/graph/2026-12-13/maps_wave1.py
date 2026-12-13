"""First-wave capability maps (handover 2026-12-13, sections 2-7)."""
from maps_common import A, AC_PROPOSED, C, EXTERNAL, Map, R, V, Y

PILOT = ("One test setting is the proving ground in Estonia (cold climate). Reported, "
         "unverified: existing barn without distributed power; nominal 230 V / 20 A property "
         "connection about 150 m from the barn; an existing trench passes the well; portable "
         "generator; mixed woodland, species and quality unverified. Nothing here is a site "
         "measurement or a physical build.")
NOT_RELEASE = ("A map is a research plan: not a design release, certification or evidence "
               "of operation.")

# ---------------------------------------------------------------------------
# CM-WORKSHOP
# ---------------------------------------------------------------------------
ws = Map(
    "CM-WORKSHOP", "local-make-and-repair", "Fabrication and tools", "first-wave",
    "Make and repair tools, machines and spare parts locally",
    "People can obtain serviceable tools, maintain assets and produce repeatable "
    "fit-for-purpose parts and products without avoidable external replacement or downtime.",
    {"minimum": ("Access to safe basic hand-tool work, workholding, measurement, sharpening and "
                 "routine repairs; dangerous or out-of-scope work referred externally.",
                 "Demonstrate a measured, documented simple repair and basic timber assembly; "
                 "inspect the workstation and safe-use arrangements.", AC_PROPOSED, [], ""),
     "baseline": ("Common timber fabrication, non-safety-critical metal repairs and repeatable "
                  "assemblies done locally; specialist operations obtained when needed.",
                  "Complete a representative basket of locally selected jobs using drawings and "
                  "acceptance criteria; record time, cost, fit and rework.", AC_PROPOSED, [], ""),
     "improved": ("Interchangeable parts or assemblies produced repeatably within specified "
                  "tolerances, sustaining a repair-to-production service.",
                  "Repeat builds with independent fit and function checks; measure lead time, "
                  "defect rate, net value and external dependency.", AC_PROPOSED, [], "")},
    baseline_note=("Thresholds are AC proposed planning thresholds (handover 2026-12-13), not "
                   "occupational safety or product certification standards. The earlier "
                   "bootstrap-level thresholds (B1, B3, B4) remain the scale for implementations."),
    improvements=["fewer jobs sent out or replaced", "shorter lead time and less downtime",
                  "documented, open designs for every part made",
                  "skills spread beyond one person"],
    primary="Fabrication and tools (enabling); serves autonomy and productive capability",
    also_serves=["Autonomy and productive capability", "Economic and livelihood security",
                 "Continuity of essential services", "Food and nutrition",
                 "Shelter and thermal comfort", "Mobility and independent living"],
    boundary=("An accessible shared workshop plus a regional specialist network; not a "
              "self-contained machine factory. Not all machines must be owned."),
    users="Households and a small shared workshop; regional specialists for machining, "
          "qualified welding and safety-critical repairs.",
    geography=PILOT,
    assumptions=["Power is needed only for powered routes; manual routes exist for every "
                 "minimum-level node.",
                 "Load-bearing, lifting, pressure, electrical and other safety-critical repairs "
                 "go to competent specialists."],
    metrics=["share of demand fulfilled", "repair success", "median lead time",
             "dimensional conformity", "rework", "labour hours", "consumables",
             "access cost", "downtime"],
    bootstrap=["Safe manual workstation, then the existing workbench, sawhorse and storage "
               "packs, then measuring, clamping and sharpening, then simple timber fixtures and "
               "farm-tool repairs.",
               "Powered tools chosen from actual job demand and available electrical capacity.",
               "Metalworking only with separation, protective controls and power.",
               "Welding table and repeatable fixtures for implements, non-critical brackets "
               "and frames; a shared maintenance and spares service.",
               "Regional machining first; buy or restore machinery only after recorded demand, "
               "utilisation and payback justify it."],
    external_dependencies=["cutting tools, abrasives and fasteners (bought)",
                           "regional machining and qualified welding services",
                           "electrical supply for powered tools (CM-ELECTRIC)"],
    bottlenecks=["no representative job basket recorded yet",
                 "electrical capacity at the workshop unverified"],
    candidate_packs=["AC-BP-WB workbench (draft)", "AC-BP-SH sawhorse (draft)",
                     "AC-BP-ST storage rack (draft)"],
    validation_plan=["Representative job basket with drawings and acceptance criteria; record "
                     "time, cost, fit and rework for each job.",
                     "Independent fit and function check of repeat builds before any "
                     "improved-level claim."],
    safety_boundary=NOT_RELEASE + " Safety-critical repairs are referred to competent "
                    "specialists; no machine is recommended for purchase because it appears here.",
    value="Potential products: benches, racks, crop tools, poultry fixtures, timber drying "
          "supports, maintenance services. Revenue unknown until demand and cost evidence exist.",
    library=["COM03", "CAP01", "CAP02", "CAP03", "CAP32", "ENT06", "ENT15", "ENT19",
             "PROFILE01", "ORG01"],
    sources=["ilo-wise-manual", "ilo-wood-workshop", "atelier-paysan-library"],
)
ws.node("W01", "ws-safe-workspace", C(
    "Safe working environment",
    "A stable, lit, organised workspace with safe circulation, ventilation, fire and dust "
    "controls, and safe-use arrangements for the work done there.",
    [R("Retrofit an existing building", "restore"), R("Hired or shared workshop", "shared"),
     R("Sheltered manual workstation", "manual")],
    risks=["fire from hot work or dust", "dust and fume exposure", "trips and poor lighting"],
    gaps=["site access, ventilation and circulation unverified",
          "training arrangements undefined; power only for powered routes"]))
ws.node("W02", "ws-metrology", V(routes=[
    R("Rules, squares, gauges and callipers", "purchase"),
    R("Outsourced measurement", "service")]),
    note="Demonstrate tolerance and repeatability against an appropriate reference.")
ws.node("W03", "ws-workshop-handling-storage", V(routes=[
    R("AC workbench pack", "fabricate", "draft, not build-ready", pack="AC-BP-WB"),
    R("AC sawhorse pack", "fabricate", "draft, not build-ready", pack="AC-BP-SH"),
    R("AC storage rack pack", "fabricate", "draft, not build-ready", pack="AC-BP-ST"),
    R("Bought bench, vice and clamps", "purchase")]),
    note="Verify stability and intended loads.")
ws.node("W04", "ws-tool-sharpening", C(
    "Maintain cutting tools",
    "Cutting edges kept serviceable: saws, chisels, plane irons, drill bits and blades "
    "sharpened or replaced before they cause unsafe work or rework.",
    [R("Files, stones and sharpening jigs", "manual"), R("Sharpening service", "service"),
     R("Replacement blades and bits", "purchase")],
    risks=["unsafe sharpening of powered blades", "downtime while tools are away"],
    gaps=["edge-condition criteria per tool", "sharpening service availability locally"]))
ws.node("W05", "ws-woodworking", V(
    name="Woodworking: cutting and shaping timber stock",
    description=("Sawing, planing, joinery and turning timber stock into parts. Log conversion "
                 "and drying are under CM-TIMBER (production library CAP04). Production library "
                 "CAP04 (timber conversion) and CAP03 (joining)."),
    routes=[R("Hand saw and plane", "manual"), R("Portable power tools", "purchase"),
            R("Stationary machines", "purchase"), R("Planing or machining service", "service")]),
    note="Dust control; power only for powered routes.")
ws.node("W06", "ws-hand-tools-fastening", V(routes=[
    R("Screws, bolts and dowels", "purchase"), R("Traditional joinery", "practice"),
    R("Adhesive bonding", "purchase")]),
    note="Joint duty and repeatability to be shown per product.")
ws.node("W07", "ws-metal-cutting-forming", C(
    "Cut, drill and form metal",
    "Metal stock cut, drilled, filed and bent to a drawing within the tolerance the job needs.",
    [R("Hacksaw, files, drill and vice", "manual"), R("Manual bending", "manual"),
     R("Regional fabrication shop", "service")],
    risks=["swarf and edge injuries", "unguarded drilling"],
    gaps=["tooling and guarding for the powered routes", "material identification"]))
ws.node("W08", "ws-metal-fabrication-welding", V(
    name="Join metal: fasteners, brazing and welding",
    description=("Joining metal by mechanical fasteners, brazing or welding, with "
                 "process-specific ventilation, fire and competency controls. A qualified "
                 "welding service is a route. Cutting and forming is ws-metal-cutting-forming. "
                 "Production library CAP01 (metal fabrication) and CAP03 (joining)."),
    routes=[R("Mechanical fasteners", "purchase"),
            R("Qualified welding or brazing service", "service"),
            R("Shop welding with competent operator", "practice")]),
    note="Access is enough at baseline; a regional service satisfies it.")
ws.node("W09", "ws-machining", V(routes=[
    R("Regional turning and milling", "service"), R("Restored manual machine tools", "restore"),
    R("CNC where justified by recorded demand", "purchase")]),
    note="Can remain regional; drawings, workholding and material identification required.")
ws.node("W10", "ws-mechanical-maintenance", V(routes=[
    R("Inspection, lubrication and standard-part replacement", "practice"),
    R("Outsourced overhaul", "service")]),
    note="Limited scope at minimum level: manufacturer requirements, isolation, competency.")
ws.node("W11", "ws-design-cad", V(
    name="Design for repeatable production",
    description=("Drawings, cut lists, templates, jigs and controlled revisions that let a part "
                 "be made again by someone else. Parametric CAD and CAM are one route."),
    routes=[R("Paper drawings and cut lists", "manual"), R("Templates and jigs", "fabricate"),
            R("Parametric CAD", "practice")]),
    note="Verify by independent reproduction.")
ws.node("W12", "ws-materials-quality", C(
    "Manage materials and product quality",
    "Stock labelled and segregated, inspected against acceptance criteria, with records; no "
    "ungraded stock in safety-critical service.",
    [R("Labelled stock and inspection records", "manual"),
     R("Material certificates where needed", "purchase")],
    risks=["unknown material used in critical service"],
    gaps=["acceptance and disposition criteria per product"]))
ws.link("ws-casting-forging", note="Supporting: not needed for any threshold.")
ws.link("ws-digital-fabrication", note="Supporting: route for W11 and repeat parts.")
ws.link("ws-polymer-recycling", note="Supporting: CM-MATERIALS decides if it is justified.")
ws.link("ws-electronics-repair", note="Supporting: electronics repair is not in the workshop "
        "thresholds.")
ws.dep("W02", "W01")
ws.dep("W03", "W01")
ws.dep("W04", "W01")
ws.dep("W04", "W03")
ws.dep("W05", "W02")
ws.dep("W05", "W03")
ws.dep("W05", "W04", "benefits-from", note="or bought replacement blades")
ws.dep("W05", "elec-site-distribution", cond="powered tools", note="power is conditional")
ws.dep("W06", "W02")
ws.dep("W06", "W03")
ws.dep("W06", "W05", "benefits-from", note="or purchased prepared parts")
ws.dep("W07", "W02")
ws.dep("W07", "W03")
ws.dep("W08", "W02")
ws.dep("W08", "W03")
ws.dep("W08", "W07", "benefits-from", note="or purchased parts")
ws.dep("W08", "skl-competence-assessment", cond="welding or brazing done in the shop")
ws.dep("W09", "W11", "benefits-from", note="drawings")
ws.dep("W10", "W02")
ws.dep("W10", "W03")
ws.dep("W11", "W02")
ws.dep("W11", "W03", "benefits-from", note="shop fixtures")
ws.dep("W12", "W01")
ws.dep("W12", "W02")
ws.dep("W12", "mat-fitness-verification", "feedback",
       note="recovered stock verified for workshop use")
ws.rule("minimum", "safe hand-tool work and routine repair", A("W01", "W02", "W03", "W04", "W10"),
        "W04 may be met by a sharpening service; W10 in limited scope.")
ws.rule("baseline", "common timber and metal work", A("W01", "W02", "W03", "W04", "W05", "W06",
                                                       "W07", "W08", "W10"),
        "W08 by access; a regional service satisfies it.")
ws.rule("improved", "repeatable production", A("W01", "W02", "W03", "W04", "W05", "W06", "W07",
                                               "W08", "W09", "W10", "W11", "W12"),
        "W09 can remain regional.")

# ---------------------------------------------------------------------------
# CM-ELECTRIC
# ---------------------------------------------------------------------------
el = Map(
    "CM-ELECTRIC", "household-electricity-access", "Energy", "first-wave",
    "Reliable and affordable electrical energy",
    "Defined critical and productive loads receive safe electricity of adequate quality, "
    "capacity and availability at an affordable lifecycle cost.",
    {"minimum": ("Defined essential loads can be served safely under normal conditions, with an "
                 "outage plan.",
                 "Load inventory, measured power and operating duration, qualified electrical "
                 "verification, contingency exercise.", AC_PROPOSED, ["esmap-mtf-2015"],
                 "Reference only: MTF Tier 1 (ESMAP 2015) is at least 3 W and 12 Wh a day, 4 "
                 "hours including 1 in the evening. Not a substitute for local electrical law."),
     "baseline": ("Normal loads and selected productive tools can be served without unsafe "
                  "overloads; a documented backup route covers the chosen critical-load duty.",
                  "Record delivered kWh, peak demand, service interruptions, power quality, "
                  "backup test and costs.", AC_PROPOSED, ["esmap-mtf-2015"],
                  "Reference only: MTF Tier 3 is at least 200 W and 1 kWh a day, 8 hours "
                  "including 3 in the evening."),
     "improved": ("Critical services survive the specified disruption; lower lifecycle cost or "
                  "dependence is demonstrated without reducing safety or service quality.",
                  "Controlled outage, transfer and recovery test; seasonal generation and load "
                  "measurements; lifecycle sensitivity analysis.", AC_PROPOSED,
                  ["esmap-mtf-2015"],
                  "Reference only: MTF Tier 5 is at least 2 kW and 8.2 kWh a day, 23 hours.")},
    baseline_note=("AC proposed planning thresholds (handover 2026-12-13). Numeric targets for "
                   "load, uptime, backup duration and affordability are derived from the "
                   "measured service profile; MTF tiers are kept as references."),
    improvements=["supply through dark winters", "lower lifetime cost per kWh",
                  "productive-use loads (pumps, tools, cold storage)",
                  "battery longevity and safe end of life"],
    primary="Energy (enabling)",
    also_serves=["Continuity of essential services", "Economic and livelihood security",
                 "Food and nutrition", "Water", "Communications and information",
                 "Shelter and thermal comfort"],
    boundary=("Delivered electrical service. Heating fuels and the thermal envelope belong to "
              "CM-THERMAL. No assumption that off-grid is preferable; independent generation "
              "is optional."),
    users="Households, the barn, well and workshop loads, shared productive machines.",
    geography=PILOT + " The reported connection is 4.6 kVA nominal before constraints: not an "
              "approved usable load or a cable-sizing basis.",
    assumptions=["Grid service is the comparator for every local generation route.",
                 "Cable sizes, trench acceptance, earthing and protection are not specified "
                 "from incomplete site data."],
    metrics=["kWh per day", "simultaneous kW/kVA", "starting loads", "interruptions",
             "voltage and frequency where applicable", "unmet critical load", "operating cost",
             "fuel use", "battery degradation"],
    bootstrap=["Load inventory and connection verification.",
               "Compare distribution upgrade, shared tools and scheduled loads.",
               "Qualified site distribution, then test critical loads.",
               "Assess backup and PV only against measured demand; compare the generator's "
               "actual continuous rating with tool starting demand."],
    external_dependencies=["grid operator connection and tariff", "licensed electrical "
                           "designer and installer", "inverters, batteries and protective "
                           "devices (bought)"],
    bottlenecks=["connection capacity and earthing unverified",
                 "no measured load profile"],
    validation_plan=["Measured load profile through a winter month.",
                     "Qualified verification of the installation; controlled transfer test of "
                     "the backup route without backfeed."],
    safety_boundary=NOT_RELEASE + " Electrical design, installation and verification are "
                    "qualified work under local rules; no cable, earthing or protection "
                    "values are given here.",
    value="Shared productive machine access and energy cost savings; no sale of power assumed.",
    library=["COM04", "CAP18", "CAP19", "MOD08", "DEP03"],
    sources=["esmap-mtf-2015"],
)
el.node("E01", "elec-load-assessment", C(
    "Determine load and service requirements",
    "A load inventory with load classes, simultaneity, starting surges, seasonal demand and "
    "growth, from metering, appliance data and logged duty cycles.",
    [R("Plug-in and clamp metering", "purchase"), R("Appliance data and duty logs", "manual"),
     R("Energy assessor", "service")],
    gaps=["no measured load profile for the barn, well and workshop"]))
el.node("E02", "elec-supply-access", C(
    "Access electrical supply",
    "A supply of confirmed capacity, quality, tariff and approvals: grid, cooperative "
    "mini-grid, shared generation or a stand-alone system.",
    [R("Grid connection or upgrade", "service"), R("Cooperative mini-grid", "shared"),
     R("Stand-alone supply", "other")],
    gaps=["connection capacity, quality and upgrade cost unverified"]))
el.node("E03", "elec-local-generation", C(
    "Generate electricity where justified",
    "On-site generation sized against measured demand and compared with purchased grid "
    "service: PV, wind, hydro or an engine generator. Not mandatory with a grid supply.",
    [R("Solar PV", "purchase"), R("Engine generator", "purchase"),
     R("Small wind or hydro where the resource exists", "purchase")],
    risks=["generation sized without measured demand"],
    gaps=["site resource data", "licensed work and economics against grid service"], sc=True),
    optional=True)
el.node("E04", "elec-battery-storage", V(
    name="Store energy or access dispatchable backup",
    description=("Batteries with a management system that protects the cells, a permitted "
                 "generator, shared backup, or a non-electrical fallback for selected loads, "
                 "sized to the required duration."),
    routes=[R("Battery and inverter", "purchase"), R("Permitted generator", "purchase"),
            R("Shared backup", "shared"),
            R("Non-electrical fallback for selected loads", "manual")]),
    note="Required for resilient service; hazard controls and duration from the service profile.")
el.node("E05", "elec-site-distribution", V(routes=[
    R("Compliant site distribution by a qualified installer", "service"),
    R("Local isolated system where appropriate", "other")]))
el.node("E06", "elec-protection-isolation-transfer", C(
    "Protect, isolate and safely transfer",
    "Approved protective devices, isolation and transfer equipment, tested by a qualified "
    "person, with no unsafe backfeed.",
    [R("Approved devices fitted by a qualified installer", "service")],
    risks=["backfeed into the grid", "untested protection"],
    gaps=["local rules for transfer switching with a generator"], sc=True))
el.node("E07", "elec-demand-management", C(
    "Manage demand and power quality",
    "Loads sequenced and scheduled so peak demand stays within supply: efficient tools, "
    "phase and load management, manual or automated control.",
    [R("Manual scheduling and load sequencing", "manual"), R("Efficient tools", "purchase"),
     R("Automated load control", "purchase")],
    gaps=["compare manual and automated approaches on measured loads"]), optional=True)
el.node("E08", "elec-service-maintenance", C(
    "Monitor, maintain and recover service",
    "Metering, periodic inspection, spares, service contracts and a documented restoration "
    "procedure for the installation.",
    [R("Inspection and metering", "practice"), R("Service contract", "service")],
    risks=["work without safe isolation"], gaps=["competency and inspection intervals"],
    sc=True))
el.link("elec-solar-pv-generation", note="Generation route under E03.")
el.link("elec-small-wind-generation", note="Generation route under E03.")
el.link("elec-micro-hydro-generation", note="Generation route under E03.")
el.link("elec-biomass-power", note="Generation route under E03.")
el.link("elec-power-conversion-control", note="Battery and PV route component.")
el.link("elec-metering-payment", note="E08 benefits from metering.")
el.dep("E02", "E01")
el.dep("E03", "E01")
for g in ("elec-solar-pv-generation", "elec-small-wind-generation",
          "elec-micro-hydro-generation", "elec-biomass-power"):
    el.dep("E03", g, group="generation", note="one generation route")
el.dep("E04", "E01")
el.dep("E04", "E02", group="supply")
el.dep("E04", "E03", group="supply")
el.dep("E04", "elec-power-conversion-control", cond="battery and inverter route")
el.dep("E05", "E01")
el.dep("E05", "E02", group="supply")
el.dep("E05", "E03", group="supply")
el.dep("E06", "E05")
el.dep("E07", "E01")
el.dep("E07", "E05")
el.dep("E08", "E05")
el.dep("E08", "E06")
el.dep("E08", "elec-metering-payment", "benefits-from")
el.dep("E08", "mnt-restoration-records", "benefits-from", note="common maintenance records")
el.rule("minimum", "essential loads served safely", A("E01", Y("E02", "E03"), "E05", "E06"))
el.rule("baseline", "normal service", A("E01", Y("E02", "E03"), "E05", "E06", "E08"),
        "Handover rule for normal service.")
el.rule("improved", "resilient service", A("E01", Y("E02", "E03"), "E04", "E05", "E06", "E08"),
        "Plus a tested outage plan; E07 reduces the capacity required.")

# ---------------------------------------------------------------------------
# CM-THERMAL
# ---------------------------------------------------------------------------
th = Map(
    "CM-THERMAL", "warm-dry-healthy-dwelling", "Shelter and thermal comfort", "first-wave",
    "Maintain warm, dry and healthy buildings year-round",
    "Occupants have a structurally safe, dry, adequately ventilated and thermally suitable "
    "environment without avoidable heating expenditure.",
    {"minimum": ("Weatherproof, safe occupied space, adequate ventilation and protection against "
                 "dangerous cold and heat. WHO proposes 18 °C as a general-population "
                 "cold-season indoor reference for temperate and cold climates; higher may be "
                 "needed for vulnerable people.",
                 "Inspect envelope and hazards; log indoor conditions during representative "
                 "weather; check applicable health and building requirements.", EXTERNAL,
                 ["who-housing-health-2018"],
                 "The 18 °C reference is external (WHO 2018); the rest of the level is an AC "
                 "proposal."),
     "baseline": ("Agreed occupied temperature and ventilation requirements achieved through "
                  "representative seasons; moisture sources controlled and no persistent damp "
                  "or mould.",
                  "Seasonal temperature and RH logs, moisture inspection, ventilation and "
                  "heating performance tests appropriate to the building.", AC_PROPOSED,
                  ["who-dampness-mould-2009"],
                  "WHO 2009: persistent dampness and microbial growth avoided or minimised."),
     "improved": ("Equivalent or better healthy indoor service with demonstrably lower "
                  "weather-normalised energy use, cost and downtime.",
                  "Pre and post energy comparison with occupancy, weather and service "
                  "conditions documented; check for unintended moisture or air-quality effects.",
                  AC_PROPOSED, ["phi-certification-criteria"],
                  "Reference only: Passive House criteria (space heating at most 15 kWh/m2a, "
                  "n50 at most 0.6/h) are one benchmark for new building, not a target here.")},
    baseline_note=("Minimum cites WHO 2018; other levels are AC proposals (handover "
                   "2026-12-13). Numeric limits are climate, building and occupancy specific."),
    improvements=["less fuel or electricity for heating", "local, low-embodied-energy materials",
                  "heating that works without grid power", "repair with local skills"],
    primary="Shelter and thermal comfort",
    also_serves=["Sleep and rest", "Physical and mental health", "Air and breathing",
                 "Economic and livelihood security"],
    boundary=("Occupied shelter and its thermal and environmental performance. Workshop "
              "buildings use a separate occupancy profile. Site drainage, access and structure "
              "are CM-INFRA."),
    users="Occupants, including vulnerable people who need warmer conditions.",
    geography=PILOT,
    assumptions=["A building is not sealed without resolving ventilation and combustion air.",
                 "Local timber is used only where suitable and qualified for its structural and "
                 "fire duty."],
    metrics=["occupied hours within the agreed envelope", "heating kWh or fuel per area",
             "CO2 as a ventilation proxy only", "moisture", "cost",
             "recovery time after an outage"],
    bootstrap=["Survey and fix water ingress.", "Establish a thermal and ventilation baseline.",
               "Compare low-cost weatherproofing and envelope measures.",
               "Select an appropriately sized heat supply; verify in real weather."],
    external_dependencies=["certified heating appliances, chimneys and heat pumps",
                           "qualified installers and chimney sweeps", "insulation materials"],
    bottlenecks=["no condition survey of the occupied building",
                 "heat-loss estimate not made"],
    validation_plan=["Seasonal temperature and RH logs in occupied rooms.",
                     "Moisture inspection after the wettest and coldest periods."],
    safety_boundary=NOT_RELEASE + " Structural, combustion, chimney, electrical and pressure "
                    "systems need qualified review.",
    value="Fuel savings, building repair services, retrofit components: quantified only after "
          "measurement.",
    library=["COM04", "COM05", "CAP20", "CAP21", "CAP22"],
    sources=["who-housing-health-2018", "who-dampness-mould-2009"],
)
th.node("H01", "shel-building-energy-design", V(
    name="Assess building condition and heat and moisture loads",
    description=("Condition survey, thermal assessment and logging of an existing or planned "
                 "building: heat loss, heating demand, moisture sources, ventilation and "
                 "comfort, by survey, logging or professional modelling."),
    routes=[R("Condition survey and logging", "manual"),
            R("Professional thermal assessment", "service"),
            R("Building energy modelling", "practice")]))
th.node("H02", "shel-moisture-exclusion", C(
    "Exclude bulk water and ground moisture",
    "Roof, gutters, drainage and foundation details that keep rain and ground water out of "
    "the building fabric.",
    [R("Roof and gutter repair", "restore"), R("Drainage and capillary breaks", "practice"),
     R("Contractor with approved details", "service")],
    risks=["hidden rot and mould from persistent leaks"],
    gaps=["site hydrology and fabric condition"]))
th.node("H03", "shel-insulation-airtightness", V(routes=[
    R("Insulation suited to the assembly", "purchase"), R("Draught sealing", "manual"),
    R("Window repair or replacement", "restore")]),
    note="Where needed; moisture-safe assembly and fire requirements first.")
th.node("H04", "shel-ventilation-moisture", V(routes=[
    R("Natural ventilation", "manual"), R("Mechanical extract", "purchase"),
    R("Balanced ventilation with heat recovery", "purchase")]),
    note="Verify actual flow where applicable.")
th.node("H05", "space-heating-cold-climate", V(routes=[
    R("Heat pump", "purchase"), R("District heat", "service"),
    R("Certified biomass appliance", "purchase"), R("Other approved heaters", "purchase")]),
    note="Where heating is required; qualified installation.")
th.node("H06", "shel-heat-storage-distribution", C(
    "Store and distribute heat",
    "Heat stored and delivered where it is needed: thermal mass, hydronic distribution, an "
    "insulated store or direct room heating.",
    [R("Thermal mass", "practice"), R("Hydronic system by an installer", "service"),
     R("Direct room heating", "purchase")],
    risks=["pressure and temperature hazards in hydronic stores"],
    gaps=["controls and approved safety devices"], sc=True), optional=True)
th.node("H07", "shel-overheating-control", C(
    "Manage overheating and solar gains",
    "Indoor temperatures kept acceptable in summer by shading, ventilation and envelope "
    "measures, with cooling only where justified.",
    [R("Shading", "manual"), R("Night ventilation", "manual"),
     R("Cooling where justified", "purchase")],
    gaps=["summer climate and building use"]), optional=True)
th.node("H08", "shel-indoor-climate-control", V(
    name="Maintain and monitor building performance",
    description=("Measuring temperature, humidity, CO2 and particles; cleaning filters, fuel "
                 "supply, inspections and maintenance of heating and ventilation; controlling "
                 "heaters, fans and valves."),
    routes=[R("Thermometer and hygrometer logs", "purchase"),
            R("Sensor logging", "purchase"), R("Service inspections", "service")]))
th.link("shel-structure-envelope", note="Supporting: structure is CM-INFRA (INF06).")
th.link("shel-frost-safe-foundation", note="Supporting: foundations are CM-INFRA (INF05).")
th.dep("H02", "H01")
th.dep("H03", "H01")
th.dep("H03", "H02")
th.dep("H04", "H01")
th.dep("H04", "elec-site-distribution", cond="powered ventilation")
th.dep("H05", "H01")
th.dep("H05", "elec-site-distribution", cond="electric heating or heat pump")
th.dep("H06", "H05")
th.dep("H07", "H01")
th.dep("H08", "H02", "benefits-from")
th.dep("H08", "H04", "benefits-from")
th.dep("H08", "H05", "benefits-from")
th.dep("H08", "mnt-restoration-records", "benefits-from", note="common maintenance records")
th.rule("minimum", "weatherproof, ventilated, protected from cold", A("H01", "H02", "H04",
                                                                      "H05"))
th.rule("baseline", "warm and dry through the seasons", A("H01", "H02", "H03", "H04", "H05",
                                                          "H07", "H08"),
        "H03 where needed, H05 where heating is required, H07 where overheating is a risk.")
th.rule("improved", "lower energy, same health", A("H01", "H02", "H03", "H04", "H05", "H07",
                                                   "H08"), "H06 is optional.")

# ---------------------------------------------------------------------------
# CM-PRESERVE
# ---------------------------------------------------------------------------
pr = Map(
    "CM-PRESERVE", "safe-food-storage", "Cold chain and storage", "first-wave",
    "Preserve nutritious food throughout the year",
    "Seasonal harvests are converted into safe usable food with predictable storage life, "
    "reduced loss and year-round availability.",
    {"minimum": ("A safe, commodity-appropriate storage route exists for selected staple and "
                 "perishable foods; unsafe batches are identified and discarded.",
                 "Record product, conditions, batch, validated procedure where needed, "
                 "inspection and discard rules.", AC_PROPOSED,
                 ["fda-storing-food-safely", "usda-home-canning-2015"],
                 "Reference parameters: refrigerated food at or below 4 °C and frozen at "
                 "-18 °C (US FDA); low-acid foods canned only by tested pressure-canning "
                 "procedures (USDA 2015)."),
     "baseline": ("A seasonal storage and processing plan meets a defined household or "
                  "community food inventory with validated methods and monitored storage.",
                  "Measure harvest input, usable output, spoilage, inventory and storage "
                  "performance through the intended period.", AC_PROPOSED,
                  ["umaine-4135-storage"],
                  "Commodity conditions from UMaine Extension #4135 (for example potatoes "
                  "3-4 °C at 90-95% RH; onions 0 °C at 65-70% RH) apply per commodity."),
     "improved": ("Reduced seasonal losses, cost or energy per usable kg; repeatable, traceable "
                  "batches suitable for intended use or lawful sale.",
                  "Compare matched products and conditions; measure yields, energy, labour and "
                  "quality; meet applicable food-business requirements.", AC_PROPOSED, [], "")},
    baseline_note=("AC proposed planning thresholds (handover 2026-12-13). No generic shelf "
                   "life or universal storage temperature: commodity-specific parameters come "
                   "from authoritative guidance (FDA, USDA 2015, UMaine #4135 kept as "
                   "references)."),
    improvements=["less post-harvest loss", "passive routes compared before powered "
                  "refrigeration", "monitored and recorded storage", "local build of stores "
                  "and dryers"],
    primary="Food and nutrition; enabling cold chain and storage",
    also_serves=["Food and nutrition", "Economic and livelihood security",
                 "Continuity of essential services"],
    boundary=("Harvest receipt through safe storage to consumption or sale; cultivation and "
              "food distribution are other maps."),
    users="Households; a shared storage or packing service if demand and law allow.",
    geography=PILOT + " Below-ground stores need site hydrology, structural, ventilation and "
              "frost assessment; excavation is not assumed appropriate.",
    assumptions=["Passive routes are compared first; no substitution where food safety "
                 "requires refrigeration.", "Sale requires local food-business compliance."],
    metrics=["kg in and out", "usable kg-months", "loss %", "temperature excursions",
             "labour and energy per usable kg", "cost", "batch traceability"],
    bootstrap=["Inventory and seasonal demand.", "Suitable dry and cool storage.",
               "Existing refrigeration or freezing if justified.",
               "Validated drying, fermentation and canning methods.",
               "Batch monitoring; demonstrate winter inventory and loss reduction."],
    external_dependencies=["refrigerators and freezers (bought)", "tested recipes and "
                           "procedures", "food-safe containers and lids"],
    bottlenecks=["no seasonal inventory or food basket defined",
                 "no measured passive-storage performance in a Baltic climate"],
    candidate_packs=["AC-BP-DR drying rack is for timber, not food"],
    validation_plan=["Track one commodity batch from harvest through the storage period: "
                     "conditions, losses and labour."],
    safety_boundary=NOT_RELEASE + " No canning schedules are invented; low-acid foods are "
                    "never treated as safe by unvalidated methods.",
    value="Dried produce, stored crops, preserves, a shared storage or packing service: "
          "subject to legality and demand.",
    library=["COM06", "CAP11", "CAP12", "CAP13", "ENT03", "ENT04", "R01"],
    sources=["nchfp-preservation", "usda-home-canning-2015", "umaine-4135-storage",
             "fda-storing-food-safely"],
)
pr.node("P01", "store-storage-planning", C(
    "Plan harvest, demand and storage",
    "A seasonal inventory: which commodities, how much, for how long and for what use, with "
    "a batch schedule and each commodity's storage requirements.",
    [R("Seasonal inventory and batch schedule", "manual")],
    gaps=["volumes and storage periods for the selected food basket"]))
pr.node("P02", "food-harvest-cleaning", V(routes=[
    R("Wash, grade and trim on cleanable surfaces", "manual"),
    R("Dry handling for dry crops", "manual")]),
    note="Avoid spreading contamination; safe water when washing.")
pr.node("P03", "store-hermetic-dry-storage", V(routes=[
    R("Dry ventilated bins", "manual"), R("Sealed food-safe containers", "purchase")]),
    optional=True, note="Commodity moisture and pest criteria.")
pr.node("P04", "store-root-cellar", V(routes=[
    R("Existing cool room", "restore"), R("Ventilated root cellar", "fabricate"),
    R("Insulated store", "fabricate")]),
    optional=True, note="Not all crops are compatible; frost control.")
pr.node("P05", "off-grid-cold-storage", V(
    name="Chilled and frozen storage",
    description=("Keeping food chilled or frozen: commodity refrigerators and freezers, a "
                 "shared cold room or a regional cold chain, powered from the grid or "
                 "off-grid (solar PV, absorption, thermoelectric), with temperature logging "
                 "and an outage plan."),
    routes=[R("Commodity refrigerator or freezer", "purchase"),
            R("Shared cold room", "shared"), R("Regional cold chain", "service")]),
    optional=True)
pr.node("P06", "store-drying", V(routes=[
    R("Solar-assisted drying", "fabricate"), R("Controlled heated drying", "purchase"),
    R("Drying service", "service")]),
    optional=True, note="Validated process and final moisture or water activity.")
pr.node("P07", "store-fermentation-canning", V(
    name="Ferment or acidify food",
    description=("Lactic fermentation and acidification with documented tested recipes and "
                 "process controls (salt, acidity, time). Heat processing in jars is "
                 "store-thermal-preservation."),
    routes=[R("Tested fermentation recipes", "practice", impl="ferm-lactic-fermentation")]),
    optional=True)
pr.node("P08", "store-thermal-preservation", C(
    "Thermally preserve food safely",
    "Heat processing in jars by tested water-bath or pressure-canning procedures with "
    "altitude adjustment, or a commercial service.",
    [R("USDA tested canning procedures", "practice", impl="can-usda-tested-canning"),
     R("Commercial processing service", "service")],
    risks=["botulism from under-processing low-acid food",
           "inaccurate pressure gauge", "untested recipes"],
    gaps=["equipment checks for the canner in use"], sc=True), optional=True)
pr.node("P09", "store-packaging-traceability", C(
    "Package, label and trace products",
    "Food-safe containers with batch and date records and stock rotation; legal labelling "
    "where food is sold.",
    [R("Batch and date labels with a stock book", "manual"),
     R("Food-safe containers", "purchase")],
    gaps=["food-contact and labelling requirements for sale"]))
pr.node("P10", "store-cold-chain-monitoring", V(routes=[
    R("Thermometers and inventory checks", "manual"), R("Data loggers", "purchase")]),
    note="Calibrated instruments where required; reject and quarantine process.")
pr.link("store-evaporative-cooling", note="Supporting: effective only in hot, dry air.")
pr.link("store-ice-and-passive-cold", note="Supporting: passive cold route for P04/P05.")
pr.link("store-refrigeration-design", note="Supporting: design tool.")
pr.dep("P01", "food-planning-distribution", "benefits-from")
pr.dep("P01", "food-field-crops-soil-fertility", "benefits-from")
pr.dep("P02", "water-distribution", cond="washing with water: a potable supply")
pr.dep("P02", "san-handwashing", "benefits-from")
for k in ("P03", "P04", "P05"):
    pr.dep(k, "P01")
    pr.dep(k, "P02")
pr.dep("P05", "elec-site-distribution", group="power", cond="powered refrigeration route")
pr.dep("P05", "elec-battery-storage", group="power", cond="powered refrigeration route")
pr.dep("P06", "P02")
pr.dep("P07", "P02")
pr.dep("P08", "P02")
for k in ("P03", "P04", "P05", "P06", "P07", "P08"):
    pr.dep("P09", k, group="route", note="any applicable storage or process route")
pr.dep("P10", "P09")
pr.rule("minimum", "one safe route per selected food",
        A("P01", "P02", Y("P03", "P04", "P05", "P06", "P07", "P08"), "P09", "P10"),
        "For each selected commodity.")
pr.rule("baseline", "seasonal plan for the food basket",
        A("P01", "P02", Y("P03", "P04", "P05", "P06", "P07", "P08"), "P09", "P10"),
        "Enough routes for the specified food basket through the year.")

# ---------------------------------------------------------------------------
# CM-TIMBER
# ---------------------------------------------------------------------------
ti = Map(
    "CM-TIMBER", "local-timber-conversion", "Materials and circularity", "first-wave",
    "Convert local timber into useful products",
    "Fit-for-purpose timber is obtained from local or regional supply and converted into "
    "usable, traceable stock and products at acceptable yield, quality, cost and "
    "environmental impact.",
    {"minimum": ("Access to identified, suitable timber stock for simple non-structural "
                 "products, with safe handling and storage.",
                 "Verify source, condition, dimensions and suitability; build and inspect a "
                 "simple item.", AC_PROPOSED, [], ""),
     "baseline": ("Selected logs or bought rough timber converted, dried and graded for defined "
                  "non-structural uses with measured yield and moisture.",
                  "Track log or rough stock to accepted product: moisture measurements, "
                  "defects and cost.", AC_PROPOSED, [], ""),
     "improved": ("A repeatable timber-to-product route with lower waste or external dependency "
                  "and validated quality; structural use only with recognised grading and "
                  "approvals.",
                  "Multiple batches across seasons, independent quality checks, measured yield, "
                  "cost and accepted service.", AC_PROPOSED, [], "")},
    baseline_note=("AC proposed planning thresholds (handover 2026-12-13). Moisture and grade "
                   "limits are set by species, use, service environment and applicable "
                   "guidance."),
    improvements=["less waste per accepted product", "lower external dependency",
                  "traceable stock from log to product"],
    primary="Materials and circularity (enabling)",
    also_serves=["Autonomy and productive capability", "Shelter and thermal comfort",
                 "Economic and livelihood security"],
    boundary=("Legal, sustainable timber access through finished stock and product. Forestry "
              "management, milling and drying are explicit here, not implied by the workshop "
              "map."),
    users="Households and the shared workshop; regional sawmills and forestry services.",
    geography=PILOT + " Local species, volumes and strength grades are not assumed.",
    assumptions=["Workshop and timber form a productive feedback loop: the workshop starts "
                 "with bought or available materials.",
                 "Structural components need recognised grading and competent design."],
    metrics=["input m3", "usable output m3", "drying time", "moisture distribution",
             "rejects and defects", "labour", "energy", "cost", "residue disposition"],
    bootstrap=["Inventory the resource; verify species and rights.",
               "Compare bought timber with a local milling service.",
               "Use the AC drying rack as a draft candidate; measure one tracked drying batch.",
               "Select stock for benches, racks and farm fixtures.",
               "Add milling equipment only when volume, access and economics support it."],
    external_dependencies=["regional sawmill or mobile milling service", "moisture meter",
                           "forestry service for harvesting"],
    bottlenecks=["species, volume and rights of the woodland unverified",
                 "no measured drying batch"],
    candidate_packs=["AC-BP-DR timber drying rack (draft)", "AC-BP-ST storage rack (draft)"],
    validation_plan=["One tracked drying batch: stack, stickers, moisture readings over time.",
                     "Yield from actual logs to accepted stock."],
    safety_boundary=NOT_RELEASE + " Felling, extraction and sawmilling are hazardous "
                    "qualified work; no strength grade is assigned by AI.",
    value="Boards, workbench components, garden fixtures, crates, non-structural furniture; "
          "fuelwood and residue value only after verified suitability.",
    library=["COM05", "CAP04", "ENT07", "R10"],
    sources=["usda-fpl-air-drying"],
)
ti.node("T01", "timber-supply", C(
    "Establish legal sustainable timber supply",
    "A known, lawful timber source with rights, species and condition recorded: bought "
    "lumber, a managed local woodland or recovered stock.",
    [R("Bought lumber", "purchase"), R("Local managed woodland", "practice"),
     R("Recovered timber", "restore")],
    gaps=["rights, species and harvesting constraints", "ecological assessment as "
          "appropriate"]))
ti.node("T02", "timber-harvest-extraction", C(
    "Safely harvest and extract logs",
    "Logs felled and extracted under a handling plan by competent people with suitable "
    "equipment; not needed for bought rough stock.",
    [R("Qualified forestry service", "service"), R("Shared equipment", "shared"),
     R("Small-scale approved manual methods", "practice")],
    risks=["felling and extraction injuries"], gaps=["competence, access and terrain"],
    sc=True), optional=True)
ti.node("T03", "timber-identification-sorting", C(
    "Identify and sort timber",
    "Species identified and material sorted by intended use, with contamination and defect "
    "assessment.",
    [R("Species identification and visual assessment", "practice"),
     R("Specialist grading", "service")],
    gaps=["intended uses and defect criteria"]))
ti.node("T04", "timber-sawmilling", C(
    "Convert logs to rough stock",
    "Logs sawn to rough boards and scantlings with guarded equipment, recorded throughput "
    "and kerf yield.",
    [R("Regional sawmill", "service"), R("Mobile milling service", "service"),
     R("Small sawmill", "purchase")],
    risks=["sawmill injuries", "poor yield from unsuitable logs"],
    gaps=["throughput and yield from actual logs"], sc=True), optional=True)
ti.node("T05", "timber-drying", C(
    "Dry and condition timber stock",
    "Stock dried to the moisture needed for its use: covered stickered air drying, bought "
    "kiln drying or a controlled kiln, with moisture measured.",
    [R("AC timber drying rack", "fabricate", "draft, not build-ready", pack="AC-BP-DR"),
     R("Covered stickered air drying", "practice"), R("Bought kiln-dried stock", "purchase"),
     R("Controlled kiln if justified", "purchase")],
    risks=["checking, warping and mould in drying"],
    gaps=["drying behaviour of the identified local species"]), optional=True)
ti.node("T06", "timber-grading", C(
    "Grade, measure and allocate timber",
    "Each piece measured, moisture-checked and allocated to a use, with qualified structural "
    "grading where required and traceability.",
    [R("Moisture meter and visual sorting", "practice"),
     R("Qualified structural grading", "service")],
    gaps=["application-specific requirements"]))
ti.node("T07", "ws-woodworking", note="Cross-map: CM-WORKSHOP W05.")
ti.node("T08", "timber-stock-storage", C(
    "Store and protect usable stock",
    "Graded stock kept flat, dry and ventilated until use, with treatment or finishing "
    "suited to its environment.",
    [R("AC storage rack", "fabricate", "draft, not build-ready", pack="AC-BP-ST"),
     R("Covered ventilated storage", "practice")],
    gaps=["safe, compatible treatments for the intended environment"]))
ti.node("T09", "timber-residue-use", C(
    "Use or dispose of residues responsibly",
    "Offcuts, sawdust and bark reused, burned as clean fuel where suitable, or recycled or "
    "disposed of lawfully; treated or unknown wood never burned as ordinary fuel or used for "
    "food contact.",
    [R("Reuse offcuts", "manual"), R("Clean biomass fuel", "practice"),
     R("Authorised recycling or disposal", "service")],
    risks=["burning treated wood"], gaps=["contamination screening"]))
ti.dep("T02", "T01", cond="own logs")
ti.dep("T03", "T01")
ti.dep("T04", "T03")
ti.dep("T04", "T02", cond="logs harvested on site")
ti.dep("T05", "T03")
ti.dep("T05", "T04", "benefits-from", note="or bought rough stock")
ti.dep("T06", "T03")
ti.dep("T06", "T05", cond="own or rough stock dried locally")
ti.dep("T07", "T06", cond="products made from own or local timber stock")
ti.dep("T08", "T06")
ti.dep("T09", "T04", "benefits-from")
ti.dep("T09", "T07", "benefits-from")
ti.dep("T05", "T07", "feedback", note="the drying rack is built in the workshop")
ti.dep("T08", "T07", "feedback", note="the storage rack is built in the workshop")
ti.dep("T04", "liv-economics", "feedback",
       note="milling equipment only when volume, access and economics support it")
ti.rule("minimum", "bought dry timber route", A("T01", "T03", "T06", "T08"))
ti.rule("baseline", "own logs or rough stock", A("T01", "T03", "T05", "T06", "T07", "T08",
                                                 "T09"),
        "Own logs add T02 and T04; outsourcing is valid. T09 wherever residues arise.")

# ---------------------------------------------------------------------------
# CM-SANITATION
# ---------------------------------------------------------------------------
sa = Map(
    "CM-SANITATION", "safe-excreta-management", "Sanitation and hygiene", "first-wave",
    "Safe sanitation and nutrient recovery",
    "People can use dignified, accessible sanitation that interrupts exposure pathways, "
    "protects water and soil, and recovers resources only where independently demonstrated "
    "safe and permitted.",
    {"minimum": ("Accessible hygienic toilet and handwashing; no uncontrolled exposure or "
                 "discharge; a safe management route identified for collected waste.",
                 "Inspect the sanitation chain, hygiene, accessibility and failure modes; "
                 "identify the responsible service provider and permitted endpoint.",
                 AC_PROPOSED, ["who-gsh-2018", "fsm-twig-quality-standards-2021"],
                 "Emergency-context reference (FSM TWiG 2021): toilets at least 30 m from water "
                 "sources unless lined; pit bottom at least 1.5 m above the water table. Local "
                 "rules govern; no setbacks are derived from assumptions."),
     "baseline": ("All selected waste streams managed through approved containment, treatment "
                  "or authorised removal; drinking-water protection and maintenance "
                  "demonstrated.",
                  "Sanitation safety plan, site-specific approval and operational checks; "
                  "records of collection, treatment and disposal.", AC_PROPOSED,
                  ["who-ssp-2022", "jmp-sdg621-metadata-2021"],
                  "JMP SDG 6.2.1 'safely managed' is the reference definition."),
     "improved": ("Safe, lawful reuse of eligible nutrients and materials reduces external "
                  "inputs or waste handling without increasing exposure, pollution or disease "
                  "risk.",
                  "Validated treatment and end-use risk controls, testing, nutrient balance, "
                  "independent review and authorisation.", AC_PROPOSED, ["who-gsh-2018"], "")},
    baseline_note=("AC proposed service thresholds (handover 2026-12-13) underpinned by WHO "
                   "2018 and sanitation safety planning; not universal effluent limits. "
                   "Untested human waste is never classed as fertiliser."),
    improvements=["no manual handling of fresh excreta", "year-round use in freezing climates",
                  "lawful, verified nutrient recovery", "lower lifetime cost"],
    primary="Sanitation and hygiene",
    also_serves=["Physical and mental health", "Water",
                 "Environmental stability and resource security", "Food and nutrition"],
    boundary=("The whole chain from user interface through containment, collection, treatment, "
              "transport and final disposal or authorised reuse. Human waste, greywater, animal "
              "manure and clean organics are distinguished."),
    users="Households and site users, including people with limited mobility; service "
          "providers who empty and treat.",
    geography=PILOT + " Reported high groundwater is a risk to investigate, not proof that any "
              "pit, septic tank, soakaway or wetland is feasible.",
    assumptions=["If safe reuse is not verified, authorised disposal is used.",
                 "Nutrient recovery is never a prerequisite for safe sanitation."],
    metrics=["service availability", "failures and overflows", "volumes by stream",
             "collection frequency", "treatment performance", "required testing", "costs",
             "verified lawful nutrient recovery"],
    bootstrap=["Assess site, existing service and water-source protection.",
               "Choose a compliant sanitation and collection pathway.",
               "Verify operation and maintenance.",
               "Separate clean organic residues and suitable manure.",
               "Assess lawful recovery options with independent review."],
    external_dependencies=["licensed emptying and treatment services",
                           "environmental authority approvals", "approved tanks and units"],
    bottlenecks=["groundwater level and local approval route unknown"],
    validation_plan=["Sanitation safety plan for the site, reviewed independently.",
                     "Records of collection, treatment and disposal through a winter."],
    safety_boundary=NOT_RELEASE + " No dimensioning, setbacks or effluent targets from "
                    "assumptions; recovery of human-derived nutrients needs validated "
                    "treatment, testing, independent review and authorisation.",
    value="Reduced organic waste costs and verified nutrient substitution; unsafe or "
          "unapproved streams are never monetised.",
    library=["COM02", "COM07", "CAP17"],
    sources=["who-gsh-2018", "who-ssp-2022"],
)
sa.node("S01", "san-sanitation-safety-planning", C(
    "Assess users, streams, site and exposure pathways",
    "A sanitation safety plan: users, waste streams, site conditions, groundwater, receptors, "
    "rules and seasonal conditions, with the exposure pathways and controls.",
    [R("WHO sanitation safety planning", "practice"), R("Site survey", "manual"),
     R("Licensed wastewater assessment", "service")],
    gaps=["groundwater, soil and sensitive receptors", "local rules"], sc=True))
sa.node("S02", "san-toilet-containment", V(routes=[
    R("Sewer-connected toilet", "service"), R("Approved on-site system", "purchase"),
    R("Permitted dry toilet", "purchase")]),
    note="Privacy, accessibility, safe maintenance.")
sa.node("S03", "san-handwashing", note="Safe water, soap, cleanable surfaces.")
sa.node("S04", "san-stream-separation", C(
    "Contain and separate waste streams",
    "Approved containment with leak, overflow and frost controls, keeping blackwater, "
    "greywater, manure and clean organics apart where allowed.",
    [R("Approved sewer, tank or container", "purchase"),
     R("Segregated systems where allowed", "purchase")],
    risks=["leak or overflow to groundwater", "frost damage"], sc=True))
sa.node("S05", "san-emptying-conveyance", V(routes=[
    R("Authorised sewer or collection service", "service"),
    R("Approved piping", "purchase")]),
    optional=True, note="Off-site routes; worker protection and traceability.")
sa.node("S06", "san-excreta-treatment", V(routes=[
    R("Municipal treatment", "service"), R("Approved on-site treatment", "purchase"),
    R("Validated biological process", "practice")]),
    note="Treat or transfer to authorised treatment; competent design, monitoring, approval.")
sa.node("S07", "san-lawful-disposal", C(
    "Dispose of treated material lawfully",
    "Treated material discharged, removed or disposed of through an authorised route within "
    "local environmental limits, with records.",
    [R("Authorised discharge", "service"), R("Licensed removal", "service")],
    gaps=["local environmental limits"], sc=True))
sa.node("S08", "san-nutrient-recovery", C(
    "Recover eligible nutrients and materials",
    "Source-separated clean compostables and appropriately managed animal manure recovered; "
    "other streams only by validated, authorised recovery.",
    [R("Composting clean organics", "practice"), R("Managed animal manure", "practice"),
     R("Authorised recovery of other streams", "service")],
    risks=["pathogen or chemical exposure through end use"],
    gaps=["evidence and legality of recovery routes"], sc=True), optional=True)
sa.node("S09", "san-operation-maintenance", C(
    "Monitor, maintain and respond to failure",
    "Inspections, service contracts, testing, isolation and a contingency plan, with defined "
    "responsibility, emergency contacts and reporting.",
    [R("Inspection schedule and log", "manual"), R("Service contract", "service")],
    sc=True))
sa.link("san-greywater-treatment", note="Part of S06 for greywater.")
sa.link("san-urine-management", note="Supporting S08: recovery only where validated and "
        "authorised.")
sa.dep("S02", "S01")
sa.dep("S03", "S01")
sa.dep("S04", "S01")
sa.dep("S04", "S02")
sa.dep("S05", "S04")
sa.dep("S06", "S04")
sa.dep("S07", "S06")
sa.dep("S08", "S01")
sa.dep("S08", "S06", "benefits-from")
sa.dep("S09", "S02")
sa.dep("S09", "mnt-restoration-records", "benefits-from", note="common maintenance records")
sa.rule("minimum", "hygienic toilet, handwashing, a known route",
        A("S01", "S02", "S03", "S04"))
sa.rule("baseline", "safe sanitation", A("S01", "S02", "S03", "S04", "S06", "S07", "S09"),
        "S05 where waste leaves the site (ANY: approved conveyance or an on-site route).")
sa.rule("improved", "safe, lawful nutrient recovery",
        A("S01", "S02", "S03", "S04", "S06", "S07", "S08", "S09"),
        "S08 is never a prerequisite for safe sanitation.")
