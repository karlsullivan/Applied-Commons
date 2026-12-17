"""Capability corrections (maintainer instruction 2026-12-14, from publication
91f8b53): the 16 mapped candidates held for targeted correction, the 9
unmapped capabilities requiring correction, the farm-tools design
relationships, and supporting roles for unmapped capabilities approved once
their role is established.

    capcorrect.py API OUT/ [--apply]      check, or apply
    capcorrect.py --rollback OUT/ API     contents, notes, map and edges back

Codes and ids are kept; a definition is corrected in place. Two splits where
the functional requirements differ materially: beekeeping from goat and sheep
husbandry (instruction), and domestic hot water from space heating (Legionella
and scalding controls; one source may serve both). CM-FOOD is reopened for
the beekeeping node and approved again with its earlier decision carried.
Corrected records stay candidates for the maintainer; safety-critical and
medical ones also need their independent check."""
import copy
import json
import os
import sys
import urllib.error
import urllib.request

DAY = "2026-12-14"
BY = "maintainer (capability approval 2026-12-14, applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), capability corrections 2026-12-14"
WHY = "capability approval (maintainer instruction 2026-12-14, publication 91f8b53)"
CAP_KEEP = ("code", "name", "description", "purpose", "requires", "produces",
            "external_dependencies", "self_reproduction_fraction", "resilience", "failure_modes",
            "confidence", "uncertainties", "safety_critical")
NEED_FIELDS = ("code", "name", "desired_state", "minimum_threshold", "baseline_threshold",
               "improved_threshold", "improvements", "baseline_status", "baseline_note")
IMPL_FIELDS = ("code", "name", "pathway", "role", "description", "licence_class",
               "safety_critical", "project_id", "comparison", "requires",
               "external_dependencies", "failure_modes")
DEP_FIELDS = ("capability", "requires", "kind", "note", "state", "source", "locator",
              "any_group", "condition", "phase")

# code: (reason held, fields corrected). "uncertainties+" appends; "routes-" drops by name.
EDITS = {
    "clo-knit-weave": ("define the functional outcome rather than prescribing knitting or weaving", {
        "name": "Make textile items from yarn or fibre where justified",
        "description": (
            "Textile items such as knitwear, fabric, blankets or felt made from yarn or fibre where "
            "making them meets a stated use (warmth, wear, washing, fit) and measured labour, cost "
            "and durability justify it over buying. The outcome is the item fit for its use, not "
            "the method: knitting, weaving, felting or a regional maker are routes."),
        "purpose": "Textile items that cannot be bought suitably or affordably, made to the need."}),
    "food-pest-weed-management": ("distinguish pest, weed and disease control requirements", {
        "name": "Protect crops from pests, diseases and weeds",
        "description": (
            "Crop losses to pests, diseases and weeds kept below the level that threatens the "
            "planned harvest, without harm to soil, water, pollinators or people. The three need "
            "different controls. Pests (insects, slugs, birds, mammals): monitoring, identification "
            "and exclusion with nets, fences and barriers, and an action threshold before any "
            "treatment. Diseases, few of which can be cured: prevention through resistant "
            "varieties, clean seed and planting material, rotation intervals, spacing and removal "
            "of infected material. Weeds: control in the period when they compete most with the "
            "crop, by cultivation, mulch and stale seedbeds, and no weed left to set seed. Approved "
            "crop protection products only where needed and as labelled."),
        "purpose": "Harvests not lost to pests, diseases or weeds."}),
    "store-drying": ("define commodity-specific safe preservation requirements", {
        "name": "Dry food to the safe endpoint for its commodity",
        "description": (
            "Plant foods dried with solar or heated air until they reach the safe endpoint for the "
            "commodity, then packed so they cannot take up moisture again. Endpoints differ by "
            "commodity and are measured, not judged by time or look: fruit, vegetables and herbs to "
            "a water activity at which moulds cannot grow, checked with an equilibrium relative "
            "humidity indicator or meter; grain, pulses and seeds to their safe storage moisture "
            "content, checked with a moisture meter, before dry storage. Raw material is sound, "
            "clean and not recently sprayed. Meat and fish are not covered: drying kills no "
            "pathogens, so they need a validated process with a heating step."),
        "uncertainties+": ["Endpoints for grain, pulses and seeds are not yet sourced in this "
                           "record; the water-activity limit for fruit, vegetables and herbs is."]}),
    "store-root-cellar": ("remove blanket storage conditions and distinguish technologies by "
                          "achievable performance", {
        "name": "Store fresh produce at the conditions each crop needs",
        "description": (
            "Fresh produce kept for its storable life at the temperature and humidity that crop "
            "needs, which differ: roots, cabbage and apples cold and humid; onions and garlic cool "
            "and dry; squash and pumpkins warmer and dry; apples and other ethylene producers kept "
            "apart from sensitive crops. A store is chosen by the conditions it can hold through "
            "the storage season in the local climate, and is monitored: an earth-sheltered root "
            "cellar or clamp stays cold and humid through a cold winter; an insulated room or "
            "cellar cooled with night air depends on outdoor temperatures; evaporative chambers "
            "and clay-pot coolers cool only in hot, dry air and suit short storage of perishables; "
            "a refrigerated store holds set conditions where power is available."),
        "purpose": "Fresh produce available for months after harvest, with low losses.",
        "uncertainties+": ["Conditions per crop are to be cited from a storage table (the root "
                           "cellar record cites one); none are claimed here."]}),
    "san-excreta-treatment": ("distinguish treatment from optional nutrient recovery", {
        "name": "Treat faeces and faecal sludge to make them safe",
        "description": (
            "Pathogens in faeces or faecal sludge reduced by storage and dehydration, composting, "
            "anaerobic digestion or engineered treatment, enough for the next step: safe handling "
            "and lawful disposal at least, shown by the process conditions achieved (time, "
            "temperature, dryness) or by tests. Use of the product on land is a separate, optional "
            "step (san-nutrient-recovery) with stricter requirements for the product, the crop and "
            "the people exposed; treatment does not assume it."),
        "purpose": "Make excreta safe to handle and dispose of."}),
    "san-stream-separation": ("distinguish containment from separation where required", {
        "name": "Contain waste streams, and separate them where required",
        "description": (
            "Every waste stream (blackwater, greywater, urine, manure, food and garden organics) "
            "held or conveyed in approved containment that does not leak, overflow or freeze, so "
            "none reaches groundwater, surface water or people untreated. Separation is a further "
            "requirement only where a chosen treatment, use or rule calls for it: urine diverted "
            "for its use, greywater kept from blackwater for simpler treatment, clean organics kept "
            "from excreta. Where no route needs separation, mixed streams in approved containment "
            "meet it. The toilet's own containment is san-toilet-containment."),
        "purpose": ("No waste stream escapes untreated, and streams are kept apart where their "
                    "treatment or use depends on it.")}),
    "elec-demand-management": ("address power quality or distinguish it from demand management", {
        "name": "Keep electrical demand within supply",
        "description": (
            "Loads sequenced, scheduled and made efficient so that demand stays within what the "
            "supply, storage and circuits can deliver: peaks and starting surges managed, essential "
            "loads kept on when supply is short, flexible loads moved to times of surplus. Manual "
            "scheduling, efficient equipment and automated load control are routes. Voltage and "
            "waveform quality at the loads is not demand management: it belongs to "
            "elec-site-distribution."),
        "purpose": "Use the electricity available without overload or outage."}),
    "elec-site-distribution": ("resolve overlap with electrical protection and isolation", {
        "name": "Distribute power to loads within voltage and capacity limits",
        "description": (
            "Power carried from each supply to the loads it serves: circuits arranged, conductors "
            "sized for current and voltage drop, cables routed and mechanically protected, and the "
            "voltage and quality at each load kept within what the equipment needs (motor starts, "
            "inverter and generator supplies, distorting loads checked). Protective devices, "
            "earthing, isolation and transfer are elec-protection-isolation-transfer. Installed by "
            "a qualified installer to local rules; AC standards 69, 88 and 89 assume it."),
        "purpose": "Usable power where it is needed, without overloaded or overheating circuits."}),
    "elec-protection-isolation-transfer": ("resolve overlap with distribution and make transfer "
                                           "conditional", {
        "name": "Protect and isolate circuits; transfer safely where there are several supplies",
        "description": (
            "Every circuit protected against overcurrent and earth faults by approved devices, with "
            "earthing and bonding, and able to be isolated safely for work; tested by a qualified "
            "person before use and after changes. Transfer is required only where more than one "
            "supply can feed the installation (grid with a generator, inverter or battery): then "
            "approved transfer equipment prevents backfeed into the grid and unintended parallel "
            "connection. A single-supply installation needs none."),
        "purpose": "Faults cleared, people protected, work done safely and no backfeed."}),
    "shel-frost-safe-foundation": ("generalise to foundations suitable for ground and climatic "
                                   "conditions", {
        "name": "Build foundations suited to the ground and climate",
        "description": (
            "Foundations that carry the building's loads on the ground present without harmful "
            "settlement, heave, sliding or decay: soil bearing capacity, drainage, groundwater, "
            "slope and shrinking or swelling clays assessed; where the ground freezes, footings "
            "below frost depth or shallow footings protected by insulation. Reusing an inspected "
            "structure, approved prefabricated foundations or a qualified contractor are routes."),
        "purpose": "Keep the building stable on its ground through every season."}),
    "shel-heat-storage-distribution": ("distinguish heat storage from distribution", {
        "name": "Store heat from intermittent sources and distribute it to rooms",
        "description": (
            "Two functions, each needed only where the heating route calls for it. Storage holds "
            "heat from an intermittent or batch source (a wood fire burned once or twice a day, "
            "solar heat, off-peak electricity) for the hours it is not running, through thermal "
            "mass, a buffer tank or a heat store sized to bridge that gap. Distribution delivers "
            "heat from where it is produced to the rooms that need it, in proportion to their heat "
            "loss, through hydronic circuits, ducts or warm-air paths. A heater in each room needs "
            "no distribution; a continuous source needs no store."),
        "purpose": "Heat available when and where it is needed."}),
    "space-heating-cold-climate": ("distinguish space heating from domestic hot water", {
        "name": "Heat living spaces through cold winters",
        "description": (
            "Living spaces kept at healthy indoor temperatures through freezing winters by heating "
            "sized to the building's heat loss: heat pumps, district heat, certified biomass "
            "appliances such as masonry heaters and wood stoves, or other approved heaters, with a "
            "fallback where an outage would leave the home unheated. Domestic hot water is "
            "shel-domestic-hot-water; heat storage and distribution are "
            "shel-heat-storage-distribution.")}),
    "water-treatment-selection": ("clarify relationships with specific water treatment "
                                  "capabilities", {
        "name": "Choose and verify treatment for the hazards found",
        "description": (
            "The treatment train chosen from source test results and the hazards found, set in "
            "order and checked to work: physical removal of turbidity and pathogens "
            "(water-filtration), pathogen inactivation (water-disinfection), and removal of "
            "specific dissolved contaminants such as arsenic, fluoride, nitrate, iron and manganese "
            "or organic chemicals by adsorption, ion exchange, membranes or another validated "
            "process; or an authorised safe supply instead. Some hazards need more than one step, "
            "usually clarification before disinfection. This capability is the choice and its "
            "verification: filtration and disinfection are carried out under their own "
            "capabilities; contaminant-specific removal is recorded here until it needs its own."),
        "purpose": "Water treated for the hazards actually present, and shown to be safe."}),
    "water-filtration": ("define contaminant removal outcomes and distinguish treatment "
                         "mechanisms", {
        "name": "Remove turbidity and pathogens by physical treatment",
        "description": (
            "Outcomes, each verified: turbidity reduced below the limit of the disinfection that "
            "follows, and, where the filter is relied on for safety, pathogens reduced by a stated "
            "log reduction for each class (bacteria, viruses, protozoa) against the WHO household "
            "water treatment performance targets. Mechanisms differ in what they achieve: "
            "settling, decanting and cloth filtration clarify only; biosand and slow sand filters "
            "strain and remove pathogens through a biological layer, only once it has matured and "
            "when used as designed; ceramic and membrane filters strain by pore size, and ceramic "
            "pots remove bacteria and protozoa well but viruses poorly. None removes dissolved "
            "chemicals: that is contaminant-specific removal (water-treatment-selection).")}),
    "ws-metal-fabrication-welding": ("resolve overlap with general assembly and fastening", {
        "name": "Weld and braze metal components",
        "description": (
            "Metal parts joined permanently by welding or brazing, with the process chosen for the "
            "material, thickness and load, process-specific ventilation, fire, electrical and "
            "competency controls, and weld quality checked where a joint carries load. A qualified "
            "welding service is a route. Bolting, riveting and other mechanical fastening are "
            "ws-hand-tools-fastening; cutting and forming is ws-metal-cutting-forming. Production "
            "library CAP01 (metal fabrication) and CAP03 (joining)."),
        "routes-": ["Mechanical fasteners"]}),
    "farm-traction-earthmoving": ("distinguish traction, excavation and material handling", {
        "name": "Traction, excavation and material handling by machine",
        "description": (
            "Three functions with different requirements, met by one machine or several. "
            "Traction: pulling and powering implements and trailers (drawbar pull, power take-off, "
            "stability on slopes). Excavation: digging trenches, foundations and stumps to the "
            "depth and reach the works need. Material handling: lifting, loading and carrying soil, "
            "timber and snow within rated capacity. Each is sized to the declared tasks; rollover "
            "protection, guarding and a competent operator apply to all three. A contractor or a "
            "shared machine is a route."),
        "purpose": "Earthworks, timber and snow clearing beyond hand tools."}),
    "food-processing-milling-pressing": ("distinguish materially different food processing "
                                         "functions", {
        "name": "Process food: milling, pressing, butchery and dairy",
        "description": (
            "Four functions with materially different requirements, each adopted on its own. Grain "
            "milling: grain cleaned and dry before milling, flour kept from moisture and pests, "
            "dust controlled. Oil pressing: seed cleaned and dried, oil filtered and stored away "
            "from light and air to delay rancidity. Butchery: lawful slaughter, hygienic cutting "
            "and chilling without a break in the cold chain. Dairy: milk from healthy animals "
            "cooled promptly and pasteurised or otherwise made safe, above all for vulnerable "
            "people. Food hygiene and the rules for selling food apply to each."),
        "purpose": "Turn harvests and livestock into food that keeps and can be used."}),
    "food-small-ruminants-bees": ("separate livestock husbandry and beekeeping", {
        "name": "Goat and sheep husbandry and housing",
        "description": (
            "Goats and sheep kept for milk, meat and fibre with adequate feed, water, shelter, "
            "health care and parasite control, secure fencing, breeding management, and the "
            "registration, movement records and slaughter the law requires. Beside the approved "
            "poultry capability (food-small-livestock); beekeeping is food-beekeeping."),
        "purpose": "Milk, meat and fibre from small ruminants."}),
    "mat-essential-chemicals": ("resolve excessively broad functional scope", {
        "name": "Supply and handle disinfection, cleaning and food-acid chemicals",
        "description": (
            "The household chemicals that mapped capabilities depend on, bought or made where "
            "justified, to a known strength, labelled, stored apart from food and incompatible "
            "chemicals, used with the protection their hazards need and disposed of safely: "
            "chlorine solutions for water disinfection, soap for handwashing and laundry, and "
            "vinegar or other food acids for acidified preserves. Other chemicals are bought as "
            "products and handled under the capability that uses them."),
        "purpose": "Disinfectant, soap and food acids available and handled safely."}),
    "mat-mineral-building-materials": ("distinguish materially different production "
                                       "requirements", {
        "name": "Produce mineral building materials: lime, earth, aggregate and concrete",
        "description": (
            "Four materials with different production requirements, each adopted on its own and "
            "checked for the use it serves. Lime: limestone burned in a kiln and slaked, with "
            "controls for kiln gases and caustic burns. Earth: soil tested for clay and sand "
            "content and, for compressed earth blocks, stabilised, pressed and cured. Aggregate: "
            "rock crushed, screened and graded to the size and cleanliness the mix needs. "
            "Concrete: mixed to a design for its strength and exposure, placed and cured, with "
            "strength tested where it carries load."),
        "purpose": "Building materials from local feedstock, fit for their use."}),
    "safety-fire-co-alarms": ("remove unnecessary restriction to solid-fuel-heated homes", {
        "description": (
            "Fire and carbon monoxide detected in time to escape, in any home: smoke alarms on "
            "every level and near sleeping areas, and carbon monoxide alarms wherever a "
            "fuel-burning appliance, an attached garage or another combustion source can release "
            "it; audible in sleeping rooms or interconnected, working through power cuts, tested "
            "and replaced on schedule.")}),
    "trans-asset-tracking": ("define asset location and tracking independently of GPS", {
        "name": "Know where vehicles, machines and shared assets are",
        "description": (
            "The location and custody of vehicles, machinery and shared assets known when they "
            "are needed, for coordination, recovery after loss or theft, and logistics: by a "
            "custody or booking log, by tags read at fixed points, by radio or cellular trackers "
            "using satellite positioning, or by a combination, chosen by how often position must "
            "be known and the coverage available. Tracking people is out of scope without their "
            "consent."),
        "purpose": "Find, coordinate and recover vehicles, machines and shared assets."}),
    "trans-snow-travel": ("define mobility in snow independently of vehicle type", {
        "name": "Move people and loads over snow",
        "description": (
            "People and loads moved over snow and ice through the winter as far and as often as "
            "needed, within safe limits for snow depth, ice and terrain: on foot with snowshoes or "
            "skis and a sled, along routes kept cleared, or by tracked vehicles, snowmobiles or "
            "tractors with tracks or chains, chosen by distance, load and frequency."),
        "purpose": "Reach buildings, stores and land through the winter."}),
    "ws-casting-forging": ("distinguish casting, forging and heat treatment requirements", {
        "name": "Cast, forge and heat-treat metal",
        "description": (
            "Three processes with different requirements, each adopted on its own. Casting: metal "
            "melted in a furnace suited to the alloy and poured into dry moulds made from "
            "patterns, with controls for molten-metal splash, steam explosions and furnace gases. "
            "Forging: metal heated in a forge and shaped by hammer or press, with controls for "
            "burns and combustion gases. Heat treatment: tool steel hardened, tempered or annealed "
            "to a specified hardness with controlled temperature and quench, with fire and "
            "explosion controls for quench oil. A foundry or smith is a route. Production library "
            "CAP06."),
        "purpose": "Make machine parts and tools from scrap and stock."}),
}
HELD_MAPPED = """clo-knit-weave food-basket-planning food-pest-weed-management store-drying
store-root-cellar san-excreta-treatment san-stream-separation elec-demand-management
elec-site-distribution elec-protection-isolation-transfer shel-frost-safe-foundation
shel-heat-storage-distribution space-heating-cold-climate water-treatment-selection
water-filtration ws-metal-fabrication-welding""".split()


def new_cap(code, name, description, purpose, failure_modes, safety_critical, uncertainties=()):
    return {"code": code, "name": name, "description": description, "purpose": purpose,
            "requires": {"tools": [], "energy": [], "materials": [], "infrastructure": [],
                         "skills": [], "knowledge": []},
            "produces": [], "external_dependencies": [], "self_reproduction_fraction": None,
            "resilience": {}, "failure_modes": list(failure_modes), "confidence": "medium",
            "uncertainties": list(uncertainties), "safety_critical": safety_critical,
            "routes": [], "bootstrap_level": None}


NEW_CAPS = [
    new_cap("food-beekeeping", "Keep honey bees",
            "Honey bee colonies kept for honey, wax and pollination: hives managed through the "
            "season, swarming controlled, varroa and brood diseases monitored and treated, "
            "colonies left enough stores to overwinter, honey extracted and stored hygienically, "
            "and apiaries registered where the law requires. Stings to keepers and neighbours "
            "managed by siting and protective clothing. Separated from food-small-ruminants-bees "
            f"on {DAY}.",
            "Honey, wax and crop pollination.",
            ["Colony losses over winter from varroa or too little stored food.",
             "Stings to keepers or neighbours, with a risk of severe allergic reaction."], False,
            ["Local rules on apiary registration and siting."]),
    new_cap("shel-domestic-hot-water", "Supply domestic hot water safely",
            "Hot water for washing, bathing, laundry and cooking supplied in the quantity and at "
            "the times the household needs, from a water heater, a heat pump, a solar or "
            "wood-fired system or a district supply. Stored and circulated hot water kept hot "
            "enough to control Legionella, outlets delivering water cool enough not to scald, and "
            "temperature and pressure relief on any closed store. Separate from space heating, "
            "though one source may serve both.",
            "Hot water for hygiene without scalding or Legionella.",
            ["Legionella growth in stored or circulated water held too cool.",
             "Scalding at outlets without temperature limiting, above all for children and older "
             "people.",
             "Rupture of a closed hot-water store without working temperature and pressure "
             "relief."], True,
            ["Storage and outlet temperature limits are to be cited from applicable guidance; none "
             "are claimed here."]),
]
NEW_LINKS = [
    ("food-beekeeping", "Food and nutrition", "supporting",
     f"Pollination and honey; separated from food-small-ruminants-bees {DAY} (CM-FOOD FD19)."),
    ("shel-domestic-hot-water", "Sanitation and hygiene", "supporting",
     "Hot water for bathing and laundry (CM-SANITATION S12 requires it)."),
    ("shel-domestic-hot-water", "Shelter and thermal comfort", "supporting",
     f"Separated from space-heating-cold-climate {DAY}."),
]
# (capability, requires, kind, note, condition); an existing edge of that kind is updated.
EDGES = [
    ("san-bathing-laundry", "shel-domestic-hot-water", "requires",
     f"Hot water for bathing and laundry; separated from space heating {DAY}.", ""),
    ("water-treatment-selection", "water-filtration", "benefits-from",
     "Selected where turbidity or pathogens call for physical removal (CM-WATER WA08).",
     "turbidity or pathogens call for physical removal"),
    ("water-treatment-selection", "water-disinfection", "benefits-from",
     "Selected where microbial hazards are present (CM-WATER WA09).",
     "microbial hazards are present"),
    # Supporting roles for unmapped capabilities approved once their role is established.
    ("ws-digital-fabrication", "ws-polymer-recycling", "benefits-from",
     "Printing feedstock from recovered plastic (pellet extruder, plastic lab).",
     "printing feedstock is made from recovered plastic"),
    ("water-filtration", "mat-ceramics", "benefits-from",
     "Ceramic pot filters are fired clay products.", "ceramic filters are made locally"),
    ("water-disinfection", "mat-essential-chemicals", "benefits-from",
     "Chlorine solution made or diluted to a known strength.", "chlorine is made or diluted locally"),
    ("san-handwashing", "mat-essential-chemicals", "benefits-from", "Soap.", ""),
    ("store-fermentation-canning", "mat-essential-chemicals", "benefits-from",
     "Vinegar or other food acids for acidified preserves.", "preserves are acidified"),
]
TECH = {"code": "tools-farm-workshop-self-build", "capability": "food-farm-tools-self-build",
        "name": "Self-build and adaptation of farm implements in a farm workshop",
        "description": ("Farm implements and hand tools built, adapted or repaired by farmers in a "
                        "workshop from open designs, by metal cutting, welding and assembly; "
                        "collective workshops and courses make it practical without owning every "
                        "tool."),
        "pathway": "fabricate", "role": "candidate_implementation", "licence_class": "unknown",
        "safety_critical": False}
ATELIER = {"name": "L'Atelier Paysan open designs for self-built farm implements",
           "description": ("Design library and training of a French farmer cooperative (staffed "
                           "since 2011): 500+ technical factsheets of farmer-made implements, a "
                           "self-build guide of 16 tools, Creative Commons share-alike "
                           "publications and 3-5 day metalwork courses. A source of designs for "
                           "the farm-workshop self-build route, not a technology of its own; its "
                           "implements serve the capabilities they do, such as soil preparation "
                           "and weed control."),
           "technology": TECH["code"]}
FOOD = "CM-FOOD"
RUMINANTS_IF = {"if": {"then": "food-small-ruminants-bees", "condition": "goats, sheep or bees are kept"}}
NEW_IFS = [{"if": {"then": "food-small-ruminants-bees", "condition": "goats or sheep are kept"}},
           {"if": {"then": "food-beekeeping", "condition": "bees are kept"}}]


def maintainer_headers():
    """The maintainer token header (migration 035), when this user can read it."""
    path = os.environ.get("AC_MAINTAINER_TOKEN_FILE", "/etc/ac-maintainer/token")
    try:
        with open(path) as f:
            return {"X-AC-Maintainer": f.read().strip()}
    except OSError:
        return {}


def call(api, method, path, body=None):
    req = urllib.request.Request(api + path, method=method,
                                 data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", **maintainer_headers()})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read().decode())


def cap_record(c):
    rec = {k: copy.deepcopy(c.get(k)) for k in CAP_KEEP}
    rec["routes"] = [{k: v for k, v in r.items() if v not in (None, "") or k == "name"}
                     for r in c.get("routes") or []]
    rec["bootstrap_level"] = c.get("bootstrap") if c.get("bootstrap") not in (None, "unknown") else None
    return rec


def impl_record(i, source_keys):
    rec = {k: copy.deepcopy(i.get(k)) for k in IMPL_FIELDS}
    rec["capability"] = i["capability"]
    rec["technology"] = i.get("technology")
    rec["bootstrap_level"] = None if i.get("bootstrap") in (None, "unknown") else i["bootstrap"]
    rec["evidence_maturity"] = (i.get("evidence_maturity") or {}).get("claimed")
    validation = {}
    for k, v in (i.get("validation") or {}).items():
        if not (v.get("answer") or v.get("source_id") or v.get("locator")
                or v.get("state") not in (None, "UNKNOWN")):
            continue
        validation[k] = {"answer": v.get("answer") or "", "state": v.get("state") or "UNKNOWN",
                         "source": source_keys.get(v.get("source_id")),
                         "locator": v.get("locator") or ""}
    rec["validation"] = validation
    return rec


def need_row(need, cats, m):
    row = {k: need.get(k) for k in NEED_FIELDS if need.get(k) is not None}
    row["category"] = cats[need["category_id"]]
    row["map"] = m
    return row


def previous(rec):
    if not rec.get("decided_by"):
        return ""
    return (f" Previous decision ({rec.get('status')}, {rec['decided_by']}, "
            f"{str(rec.get('decided_at') or '')[:10]}): {rec.get('decision_note') or ''}")


def food_map(m):
    m = copy.deepcopy(m)
    for x in m["nodes"]:
        if x["capability"] == "food-small-ruminants-bees":
            x["note"] = "Goats and sheep beside the poultry of FD11 (change 6)."
    m["nodes"].append({"key": "FD19", "capability": "food-beekeeping", "optional": True,
                       "note": f"Bees, separated from FD18 ({DAY}).", "covers": {}})
    hits = 0
    for r in m["rules"]:
        expr = r["expr"]["all"]
        if RUMINANTS_IF in expr:
            i = expr.index(RUMINANTS_IF)
            expr[i:i + 1] = NEW_IFS
            hits += 1
    return m, hits


def plan(g):
    caps = {c["code"]: c for c in g["capabilities"]}
    problems = []
    rows = []
    for code, (_, fields) in EDITS.items():
        c = caps.get(code)
        if c is None or c["status"] != "candidate":
            problems.append(f"{code}: not a candidate")
            continue
        rec = cap_record(c)
        for k, v in fields.items():
            if k == "uncertainties+":
                rec["uncertainties"] = list(rec["uncertainties"] or []) + [u for u in v if u not in (rec["uncertainties"] or [])]
            elif k == "routes-":
                before = len(rec["routes"])
                rec["routes"] = [r for r in rec["routes"] if r["name"] not in v]
                if len(rec["routes"]) != before - len(v):
                    problems.append(f"{code}: route to drop not found")
            else:
                rec[k] = v
        rows.append(rec)
    for c in NEW_CAPS:
        if c["code"] in caps:
            problems.append(f"{c['code']} exists")
    links = [{"capability": c, "category": cat, "need": None, "relevance": rel, "note": note,
              "state": "INFERRED", "source": None, "locator": ""} for c, cat, rel, note in NEW_LINKS]
    old_edges = {(d["capability"], d["requires"], d["kind"]): d for d in g["dependencies"]}
    deps = []
    for c, r, kind, note, cond in EDGES:
        base = old_edges.get((c, r, kind))
        d = dict(base) if base else {"capability": c, "requires": r, "kind": kind, "state": "INFERRED",
                                     "source": None, "locator": "", "any_group": "", "phase": ""}
        d["note"], d["condition"] = note, cond
        deps.append({k: d.get(k, "") for k in DEP_FIELDS})
        if r not in caps and r not in {x["code"] for x in NEW_CAPS}:
            problems.append(f"edge {c} -> {r}: no capability")
    food = next(n for n in g["needs"] if (n.get("map") or {}).get("key") == FOOD)
    fmap, hits = food_map(food["map"])
    if hits != 1 or food["status"] != "approved":
        problems.append(f"{FOOD}: ruminants gate found {hits} times, status {food['status']}")
    impls = {i["code"]: i for i in g["implementations"]}
    if TECH["code"] in impls:
        problems.append(f"{TECH['code']} exists")
    if impls["tools-atelier-paysan"]["status"] != "approved":
        problems.append("tools-atelier-paysan is not the approved record")
    return rows, links, deps, food, fmap, problems


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    rows, links, deps, food, fmap, problems = plan(g)
    print("revision", g["graph_revision"], "| corrected", len(rows), "| new", [c["code"] for c in NEW_CAPS],
          "| links", len(links), "| edges", len(deps), "| FD19 + gate split")
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    cats = {c["id"]: c["name"] for c in g["categories"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    impls = {i["code"]: i for i in g["implementations"]}
    atelier = impls["tools-atelier-paysan"]
    base = {"origin": "maintainer", "proposed_by": PROPOSER}
    fid = need_ids[food["code"]]
    what_food = (f"food-small-ruminants-bees separated into goat and sheep husbandry (FD18, if goats "
                 f"or sheep are kept) and food-beekeeping (FD19, new, optional, if bees are kept) "
                 f"at the improved level")
    call(api, "POST", f"/graph/needs/{fid}/decision", {"decision": "candidate", "decided_by": BY,
         "note": f"Reopened {DAY} for the {WHY}: {what_food}."})
    what_tools = (f"reclassified {DAY} on the maintainer's instruction ({WHY}): a design library "
                  f"and training for the farm-workshop self-build route, realising the new "
                  f"technology {TECH['code']}, not a technology of its own")
    call(api, "POST", f"/graph/implementations/{atelier['id']}/decision",
         {"decision": "candidate", "decided_by": BY, "note": f"Reopened: {what_tools}."})
    arec = impl_record(atelier, source_keys)
    arec.update(ATELIER)
    update = {**base, "summary": f"{WHY}: corrections", "capabilities": rows + NEW_CAPS,
              "links": links, "dependencies": deps, "implementations": [TECH, arec],
              "needs": [need_row(food, cats, fmap)]}
    r = call(api, "POST", "/graph/updates", update)
    print("update", r["update_id"], r["counts"], r["skipped"])
    note = (f"Approved again {DAY} by the maintainer ({WHY}): {what_food}. Thresholds unchanged. "
            "Covers the capability architecture and acceptance framework only, not its "
            "capabilities, technologies or designs." + previous(food))
    call(api, "POST", f"/graph/needs/{fid}/decision",
         {"decision": "approved", "decided_by": BY, "note": note[:2000]})
    call(api, "POST", f"/graph/implementations/{atelier['id']}/decision",
         {"decision": "approved", "decided_by": BY,
          "note": (f"Approved again {DAY}, content unchanged: {what_tools}. Approval records the "
                   f"entry, not that the design is proven." + previous(atelier))[:2000]})
    cap_ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    for code, (reason, _) in EDITS.items():
        held = "Held" if code in HELD_MAPPED else "Listed"
        call(api, "POST", f"/graph/capabilities/{cap_ids[code]}/decision", {
            "decision": "candidate", "decided_by": BY,
            "note": (f"{held} {DAY} by the maintainer for targeted correction ({WHY}): {reason}. "
                     f"Corrected {DAY} in graph update {r['update_id']}; awaiting the "
                     f"maintainer's approval.")})
    for c in NEW_CAPS:
        call(api, "POST", f"/graph/capabilities/{cap_ids[c['code']]}/decision", {
            "decision": "candidate", "decided_by": BY,
            "note": f"Created {DAY} by splitting a record the maintainer asked to be corrected "
                    f"({WHY}); a candidate for the maintainer."})
    json.dump({"update_id": r["update_id"], "skipped": r["skipped"]},
              open(os.path.join(out, "done.json"), "w"))
    after = call(api, "GET", "/graph/export?candidates=true")
    json.dump(after, open(os.path.join(out, "after.json"), "w"))
    st = {n["map"]["key"]: n["status"] for n in after["needs"] if n.get("map")}
    print("revision", after["graph_revision"], "| maps", {s: list(st.values()).count(s) for s in set(st.values())},
          "| problems", after["problems"])
    return 2 if r["skipped"] else 0


def rollback(out, api):
    g = json.load(open(os.path.join(out, "pre.json")))
    by = f"{BY} (rollback)"
    base = {"origin": "maintainer", "proposed_by": by}
    caps = {c["code"]: c for c in g["capabilities"]}
    cats = {c["id"]: c["name"] for c in g["categories"]}
    need_ids = {n["code"]: n["id"] for n in call(api, "GET", "/graph/needs")}
    cap_ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    now = call(api, "GET", "/graph/export?candidates=true")
    impl_ids = {i["code"]: i["id"] for i in now["implementations"]}
    atelier = next(i for i in g["implementations"] if i["code"] == "tools-atelier-paysan")
    food = next(n for n in g["needs"] if (n.get("map") or {}).get("key") == FOOD)
    fid = need_ids[food["code"]]
    call(api, "POST", f"/graph/needs/{fid}/decision", {"decision": "candidate", "decided_by": by, "note": "rollback"})
    call(api, "POST", f"/graph/implementations/{impl_ids[atelier['code']]}/decision",
         {"decision": "candidate", "decided_by": by, "note": "rollback"})
    old_edges = {(d["capability"], d["requires"], d["kind"]): d for d in g["dependencies"]}
    deps = [{k: old_edges[(c, r, kind)].get(k, "") for k in DEP_FIELDS}
            for c, r, kind, _, _ in EDGES if (c, r, kind) in old_edges]
    r = call(api, "POST", "/graph/updates", {
        **base, "summary": "rollback: capability corrections 2026-12-14",
        "capabilities": [cap_record(caps[k]) for k in EDITS], "dependencies": deps,
        "implementations": [impl_record(atelier, source_keys)],
        "needs": [need_row(food, cats, food["map"])]})
    print("rollback update", r["counts"], r["skipped"])
    call(api, "POST", f"/graph/needs/{fid}/decision", {"decision": "approved", "decided_by": food["decided_by"],
         "note": food["decision_note"] or "", "independent_check": food.get("independent_check")})
    call(api, "POST", f"/graph/implementations/{impl_ids[atelier['code']]}/decision",
         {"decision": "approved", "decided_by": atelier["decided_by"], "note": atelier["decision_note"] or ""})
    for k in EDITS:
        c = caps[k]
        call(api, "POST", f"/graph/capabilities/{cap_ids[k]}/decision", {
            "decision": "candidate", "decided_by": c.get("decided_by") or by,
            "note": c.get("decision_note") or ""})
    for c in NEW_CAPS:
        call(api, "POST", f"/graph/capabilities/{cap_ids[c['code']]}/decision",
             {"decision": "rejected", "decided_by": by, "note": "rollback of capability corrections 2026-12-14"})
    call(api, "POST", f"/graph/implementations/{impl_ids[TECH['code']]}/decision",
         {"decision": "rejected", "decided_by": by, "note": "rollback of capability corrections 2026-12-14"})
    for c, req, kind, _, _ in EDGES:
        if (c, req, kind) in old_edges:
            continue
        for x in call(api, "GET", f"/graph/capabilities/{cap_ids[req]}")["required_by"]:
            if x["capability"] == c and x["status"] == "active":
                call(api, "POST", f"/graph/dependencies/{x['id']}/decision",
                     {"decision": "rejected", "decided_by": by, "note": "rollback"})
    print("rolled back")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
