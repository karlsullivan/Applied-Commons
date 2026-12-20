"""Capability closeout from the external review of 2026-12-20
(AC_Capability_Review_20261220.md and AC_Approved_146_20261220.csv, pasted by
the maintainer 2026-12-20): the 39 approved capabilities it marks revise, the
13 Group A and B candidates it marks revise, and the five classification
findings kept as capabilities with a sharper outcome. Codes are kept; the
text is corrected in place. `purpose` is the required outcome the site shows.

  Approved, neither safety-critical nor medical: reopened, corrected and
    approved again on the maintainer's approval of this batch, the previous
    decision carried.
  Approved, safety-critical or medical: reopened and corrected, left a
    candidate; review_due queues its independent graph-review of the new
    revision, and the maintainer decides.
  Candidates: corrected; their graph-review follows the same way.

The four classification findings that retire a record (gov-ownership-legal,
gov-succession-closure, gov-risk-accountability, mnt-asset-register) change
approved maps and are a separate step.

    capreview.py API OUT/ [--apply] [--show]
    capreview.py --rollback OUT/ API
"""
import copy
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "capcorrect", os.path.join(HERE, "..", "2026-12-14-capability-approval", "capcorrect.py"))
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
call, cap_record, previous = cc.call, cc.cap_record, cc.previous

DAY = "2026-12-20"
BY = "maintainer (Karl Sullivan; capability review 2026-12-20, applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), capability review 2026-12-20"
WHY = "external capability review 2026-12-20 (AC_Capability_Review_20261220.md)"
MEDICAL = ("Physical and mental health", "Reproductive and early-life needs")

# code: (review reference, {field: text}). "fm" replaces failure modes by their start.
EDITS = {
    # Approved: revise
    "ws-hand-tools-fastening": ("7", {
        "description": "Parts assembled, fastened (screws, bolts, rivets, joinery, adhesives) and "
                       "finished into a usable product.",
        "purpose": "An assembly that meets its fit, fastening and finish specification."}),
    "shel-building-energy-design": ("9", {
        "purpose": "A documented estimate of heat loss and moisture loads, with its assumptions, "
                   "uncertainties and the defects observed."}),
    "clean-cooking": ("11", {
        "description": "Cooking with fuels and stoves whose emissions in the stated use meet the "
                       "WHO indoor air targets, a chimney or hood where they do not, stoves used and "
                       "maintained as designed, and ventilation and carbon monoxide alarms where "
                       "fuel is burned.",
        "purpose": "Food cooked with emissions within the indoor air targets for the fuel and "
                   "stove in use."}),
    "comms-sensor-network": ("13", {
        "description": "Timestamped readings from sensors on tanks, cellars, greenhouses and gates "
                       "across the property delivered to the receiving system, over cable, "
                       "fieldbus, low-power radio such as LoRaWAN, Wi-Fi or another link suited to "
                       "the distance and power available.",
        "purpose": "Sensor readings of stated freshness and integrity at the receiving system."}),
    "ctrl-process-automation": ("16", {
        "description": "Controllers and actuators that keep heating, ventilation, greenhouse "
                       "climate, irrigation, pumps or loads within a defined operating envelope, "
                       "with a specified response to sensor loss, actuator failure and restart: "
                       "thermostats and relays, microcontroller and PLC controllers, and home "
                       "automation platforms. Protection against harm is independent of routine "
                       "control.",
        "purpose": "A process held within its defined operating envelope, with a specified "
                   "response to faults."}),
    "liv-economics": ("20", {
        "description": "Capacity, labour, materials, waste, equipment and overheads each counted "
                       "once from trial batches and quotes, a target price set and the break-even "
                       "volume known. Prices agreed with buyers are exc-terms-offers.",
        "purpose": "A unit cost and target price from measured inputs."}),
    "safety-fire-co-alarms": ("26", {
        "description": "Smoke alarms covering escape routes and the rooms where fires start, and "
                       "carbon monoxide alarms wherever fuel is burned or a garage is attached, "
                       "each to its own requirements, audible in every bedroom, working through "
                       "power cuts and tested on a schedule.",
        "purpose": "A tested alarm that reaches every occupant, including sleepers, within the "
                   "stated coverage."}),
    "health-first-aid": ("41", {
        "description": "Recognising injuries and sudden illness, calling emergency services early "
                       "and giving first aid within the first-aider's training until care is "
                       "handed over: CPR, choking, bleeding control, burns, hypothermia and heat "
                       "illness. Care beyond first aid is for clinicians.",
        "purpose": "Recognition, escalation and first aid within competence until handover to "
                   "emergency services."}),
    "elec-local-generation": ("42", {
        "name": "Generate electricity on site",
        "description": "Electricity generated on site and delivered at the stated power, voltage "
                       "and availability under the site's conditions: solar PV, an engine "
                       "generator, small wind, micro-hydro or biomass gasification, each a "
                       "technology of this capability. Whether to generate rather than buy is "
                       "decided on the map against measured demand and the grid's cost.",
        "purpose": "Electricity of stated power and availability under stated conditions."}),
    "health-medicines-access": ("58", {
        "description": "Prescribed and over-the-counter medicines bought lawfully from pharmacies, "
                       "with supply kept through winter and travel disruption, stored as the label "
                       "says (temperature, light, out of children's reach), and expired or unused "
                       "medicines returned through the local disposal route, in many countries a "
                       "pharmacy. Storage keeps a medicine as supplied; it does not show the "
                       "medicine suits the person. The household does not make or compound "
                       "medicines.",
        "purpose": "A continuous supply of correctly stored, in-date medicines for each person "
                   "who depends on them."}),
    "food-small-livestock": ("62", {
        "description": "Poultry kept for eggs and meat: housing, feed, water, predator protection, "
                       "health care, welfare and the registration the law requires. Used litter is "
                       "composted before any use on land.",
        "purpose": "Eggs or meat at the planned output, with the birds' welfare requirements "
                   "met."}),
    "health-prevention-screening": ("64", {
        "purpose": "The vaccination and screening schedules that apply to each person completed "
                   "and recorded, under clinical oversight."}),
    "clo-knit-weave": ("65", {
        "description": "Knitwear, fabric, blankets and felt made from yarn or fibre to the "
                       "properties their use needs (warmth, wear, washing, fit): knitting, weaving, "
                       "felting or a regional maker.",
        "purpose": "Fabric and textile items with the properties their use needs."}),
    "ws-electronics-repair": ("74", {
        "description": "Low-voltage electronic and electrical assemblies diagnosed, repaired and "
                       "made: testing, soldering, reflashing firmware, replacing boards, PCB "
                       "design and assembly, wiring looms and control panels. A new assembly is "
                       "accepted against its test specification; a repaired one is tested before "
                       "it goes back into use. Work on mains voltage, large stored energy "
                       "(capacitors, battery packs) or equipment whose failure can injure is "
                       "qualified work.",
        "purpose": "Electronic assemblies that pass their test specification, made new or "
                   "returned to use after repair."}),
    "food-dairy-processing": ("77", {
        "description": "Milk from healthy animals cooled promptly and made safe by a validated "
                       "step, normally pasteurisation at a stated time and temperature, above all "
                       "for children, older people and during pregnancy; then made into butter, "
                       "cheese and yoghurt hygienically, each process with its own controls. Any "
                       "product from unpasteurised milk needs a food-process review.",
        "purpose": "Milk passed through a validated safety step, and dairy foods made from it "
                   "under hygienic controls."}),
    "ws-metrology": ("87", {
        "name": "Measure parts against specifications",
        "description": "Dimensions and properties of parts measured with a method suited to the "
                       "tolerance (rules, squares, callipers, micrometers, dial indicators, "
                       "surface plates and gauges) and reported against the specification. "
                       "Accepting material is ws-materials-quality.",
        "purpose": "Measured values reported against the specified tolerance, by a method "
                   "suited to it."}),
    "comms-offline-knowledge": ("93", {
        "name": "Retrieve maps and instructions offline",
        "description": "Maps, navigation, reference works and manuals kept on local devices and "
                       "retrievable with the network disconnected, each copy showing its date.",
        "purpose": "Maps and instructions retrieved without a network, with the age of each copy "
                   "known."}),
    "ws-polymer-recycling": ("95", {
        "description": "Waste thermoplastics sorted by identified polymer, unknown feedstock "
                       "rejected, then shredded, extruded, injection moulded or pressed into stock "
                       "or parts of stated quality, with fumes and heat controlled for each "
                       "process. Printing parts from the stock is ws-digital-fabrication.",
        "purpose": "Stock or parts of stated quality from accepted waste polymers."}),
    "comms-site-network": ("99", {
        "name": "Connect devices across a site",
        "description": "Devices in the house, barns, workshop and fields connected with stated "
                       "coverage and availability, by cable, fibre, point-to-point radio bridges, "
                       "Wi-Fi or mesh as distance and conditions suit. Sensor telemetry is "
                       "comms-sensor-network; the outside connection is comms-internet-backhaul.",
        "purpose": "Network service with stated coverage and availability across the site."}),
    "food-pest-weed-management": ("102", {
        "description": "Crop damage held within a stated limit for each crop by monitoring and "
                       "controls specific to the crop and the pest, disease or weed. Pests: "
                       "monitoring, nets, fences and barriers, treating only above a threshold. "
                       "Diseases: resistant varieties, clean seed, rotation and removing infected "
                       "plants. Weeds: cultivation, mulch and stale seedbeds while they compete "
                       "most. Approved products only where needed, as labelled.",
        "purpose": "Pest, disease and weed damage within the stated limit for each crop, shown "
                   "by monitoring."}),
    "winter-protected-cultivation": ("104", {
        "purpose": "The growing season extended by a stated period under stated energy and "
                   "climate assumptions."}),
    "safety-fire-response": ("106", {
        "description": "Everyone warned and out first: two ways out of sleeping areas that "
                       "everyone knows, a meeting point outside, and the rescue service called "
                       "early. Extinguishers and a fire blanket suited to the fires the home can "
                       "have, kept by the kitchen, heater and workshop and serviced, used only on "
                       "a small fire with a clear exit behind the user.",
        "purpose": "Everyone warned and out by a known route; a small fire tackled only when it "
                   "is safe and an exit is clear."}),
    "comms-emergency-calling": ("108", {
        "description": "Calling the emergency number from the house and work areas: a phone with "
                       "coverage where people are, the number and the location known, a fallback "
                       "where coverage fails (a landline, another network, a satellite messenger "
                       "or a neighbour), and the call path kept working through power and network "
                       "outages. Verified by safe non-emergency methods, never by calling the "
                       "emergency number to test.",
        "purpose": "A verified way to reach emergency services from each part of the property, "
                   "within stated coverage, with a fallback."}),
    "health-maternal-infant-care": ("109", {
        "purpose": "Timely access to antenatal, birth, postnatal and newborn care, with "
                   "escalation and continuity arranged in every season."}),
    "comms-public-warning": ("111", {
        "name": "Receive public warnings",
        "description": "National and local emergency warnings received by everyone at the "
                       "property, including through power and network outages: cell broadcast, "
                       "SMS, sirens, battery radio. Acting together on them is "
                       "con-warning-coordination.",
        "purpose": "Warnings received by everyone at the property under the stated outages."}),
    "water-filtration": ("114", {
        "description": "Turbidity reduced below the limit of the disinfection that follows and, "
                       "where the filter is relied on for safety, pathogens reduced by a verified "
                       "log removal for the process and conditions. Settling and cloth filters only "
                       "clarify; mature biosand and slow sand filters, ceramic and membrane filters "
                       "also remove pathogens (ceramic pots remove viruses poorly). These filters "
                       "do not remove dissolved chemicals; processes that can (reverse osmosis, "
                       "adsorption, ion exchange) are water-treatment-selection.",
        "purpose": "Water clarified below the limit of the disinfection that follows and, where "
                   "relied on, a verified pathogen reduction."}),
    "health-primary-care-access": ("115", {
        "name": "Reach primary health care",
        "description": "Every household member able to get primary care (a family doctor or "
                       "health centre) within the time their condition needs, in every season: "
                       "appointments, a telephone advice line, remote consultation where offered, "
                       "and registration with a provider where the country requires it. Long-term "
                       "conditions, medicines and allergies noted at home for anyone who has them.",
        "purpose": "Primary care reached within the time each condition needs."}),
    "shel-indoor-air-cleaning": ("116", {
        "description": "Fine particles in room air reduced by filtration sized to the room's "
                       "volume and the cleaner's clean-air delivery rate, for wildfire smoke and "
                       "indoor sources that source control and ventilation do not remove. Particle "
                       "filters do not remove smoke gases or carbon monoxide.",
        "purpose": "Indoor fine particles reduced by a stated amount at the stated airflow."}),
    "safe-water-storage": ("118", {
        "description": "Treated water protected between filling and use: covered, narrow-necked "
                       "household containers with a tap or a clean way to pour, and tanks for "
                       "households and communities, each with contamination barriers that are "
                       "checked.",
        "purpose": "Treated water kept at the quality it had when filled until it is used."}),
    "ws-safe-workspace": ("119", {
        "name": "Maintain safe workshop conditions",
        "description": "Hazards of the work done in the workshop identified and controlled: a "
                       "stable, lit, organised space with safe circulation, ventilation, fire and "
                       "dust controls and safe-use arrangements, checked on a schedule.",
        "purpose": "Workshop hazards identified, controlled and checked."}),
    "store-hermetic-dry-storage": ("125", {
        "purpose": "Dried grain and pulses kept for a stated period within an acceptable quality "
                   "loss, set by commodity and storage conditions."}),
    "store-root-cellar": ("126", {
        "purpose": "Each crop stored for its stated period at its conditions within an "
                   "acceptable spoilage, apart from incompatible crops."}),
    "shel-domestic-hot-water": ("128", {
        "description": "Hot water for washing, bathing, laundry and cooking in the amounts the "
                       "household needs, from an electric or gas heater, a heat pump, a solar or "
                       "wood-fired system or a district supply; stored and circulating water kept "
                       "at the temperatures that control Legionella for that system, outlet "
                       "temperatures limited where scalding is a risk, relief valves on closed "
                       "stores, all checked by measurement.",
        "purpose": "Hot water in the amounts needed, with Legionella and scalding risks "
                   "controlled and verified for the system in use."}),
    "health-tick-borne-disease-prevention": ("134", {
        "description": "Tick bites reduced by clothing, repellents and checks, ticks removed "
                       "promptly, early signs of Lyme disease recognised, and vaccination against "
                       "tick-borne encephalitis where it is endemic. The TBE vaccine does not "
                       "protect against Lyme disease.",
        "purpose": "Less exposure to tick bites, and access to the vaccination that applies."}),
    "san-excreta-treatment": ("136", {
        "name": "Treat faeces and faecal sludge",
        "description": "Pathogens in faeces and faecal sludge reduced to the verified level its "
                       "downstream route requires (handling, disposal, or use on land under "
                       "san-nutrient-recovery), by storage and drying, composting, anaerobic "
                       "digestion or engineered treatment, shown by the time, temperature and "
                       "dryness reached or by tests.",
        "purpose": "Treated material meeting the verified requirement of its downstream route."}),
    "proc-biological-treatment": ("137", {
        "description": "Bacteria in a biofilter, reed bed or aerobic unit convert ammonia to "
                       "nitrate and break down organic matter: nitrifying biofilters in aquaculture "
                       "and aquaponics, constructed wetlands and aerobic units for greywater, sized "
                       "to the load with the conditions the bacteria need. Nitrification does not "
                       "remove total nitrogen; that needs denitrification.",
        "purpose": "Specified constituents (ammonia, organic load) converted or reduced to "
                   "measured limits."}),
    "water-distribution": ("141", {
        "purpose": "The specified quantity and quality of water at each point of use, under "
                   "defined access conditions."}),
    "water-acquisition": ("143", {
        "description": "Water from groundwater (dug or drilled wells), springs, rain or surface "
                       "water developed to a stated yield and reliability. Protecting the source is "
                       "water-source-protection; lifting the water is water-lifting.",
        "purpose": "A source of stated usable yield and reliability."}),
    "water-quality-testing": ("144", {
        "purpose": "A documented result for the specified parameters against decision limits, "
                   "with its uncertainty and an escalation when a limit is exceeded."}),

    # Approved: classification findings kept as capabilities with a sharper outcome
    "elec-supply-access": ("0", {
        "name": "Connect a usable electricity supply",
        "description": "A supply connection of stated capacity, voltage and availability at the "
                       "point where site distribution starts: the grid, a cooperative mini-grid, "
                       "shared generation or a stand-alone system. Tariffs and approvals are "
                       "recorded on the map.",
        "purpose": "A usable supply at the site's connection point."}),
    "timber-supply": ("32", {
        "name": "Assess woodland and set a sustainable cut",
        "description": "Standing timber inventoried by species, volume and condition, and the cut "
                       "set within the woodland's sustainable yield and the felling permission. "
                       "Bought timber is an external supply, recovered stock is mat-item-recovery, "
                       "and accepting stock is timber-grading.",
        "purpose": "A felling plan within the sustainable yield."}),
    "clo-footwear-care": ("73", {
        "purpose": "Ordinary footwear made or repaired to fit and serve its use."}),
    "mat-mineral-building-materials": ("75", {
        "purpose": "Each material made to the specification of its use and checked by its own "
                   "test."}),
    "san-urine-management": ("138", {
        "description": "Urine collected by urine-diverting toilets and urinals "
                       "(san-toilet-containment), stored until sanitised for the time and "
                       "temperature WHO gives, and applied to land within permitted limits or "
                       "disposed of safely.",
        "purpose": "Stored urine sanitised and applied within permitted limits."}),

    # Candidates, Group A and B: revise (suggested outcomes as purpose)
    "proc-aeration": ("A01", {
        "description": "Oxygen dissolved into water, and carbon dioxide stripped from it, by "
                       "blowers and diffusers, airlifts, paddles or cascades, sized to the oxygen "
                       "demand with a backup for animals that depend on it: fish tanks and ponds, "
                       "aquaponics and aerobic wastewater treatment. Air for composting is "
                       "mat-organic-processing.",
        "purpose": "The required dissolved oxygen and, where specified, carbon dioxide range "
                   "held in the water under the stated demand.",
        "fm": {"Air supply failure: fish can die within minutes to hours":
               "Loss of air, including a power cut that stops the backup with the main supply: "
               "the time stock survives depends on species, stocking and temperature, and is "
               "stated for each system."}}),
    "farm-traction-earthmoving": ("A04", {
        "purpose": "An excavation or earthwork to specified lines, levels, stability and, where "
                   "applicable, compaction."}),
    "safety-radon": ("A05", {
        "name": "Reduce indoor radon exposure",
        "description": "Indoor radon reduced where the long-term test (air-quality-assessment) "
                       "exceeds the national reference level: sealed slab and radon barrier, "
                       "sub-slab depressurisation with a fan where soil radon is high, and "
                       "balanced ventilation, verified by retesting after the work and after "
                       "changes to ventilation. Soil gas is the main source; well water and "
                       "building materials add to it.",
        "purpose": "Indoor radon exposure reduced and verified against the reference level by "
                   "representative measurements."}),
    "food-oil-pressing": ("A08", {
        "description": "Oil seed cleaned, conditioned and pressed in screw or ram presses, the oil "
                       "settled or filtered and stored away from light, heat and air; the press "
                       "cake kept separate, and used as food or feed only with evidence that it "
                       "suits that use.",
        "purpose": "Clarified oil from suitable seed to a defined end-use specification, with "
                   "the residual cake segregated."}),
    "shel-frost-safe-foundation": ("A10", {
        "purpose": "Design loads supported within specified movement and stability limits under "
                   "the site's ground, moisture and seasonal conditions.",
        "fm": {"An unheated space (porch, garage, carport, utility room)":
               "Under the IRC prescriptive method (R403.3), a frost-protected shallow foundation "
               "is allowed only beneath buildings kept at a monthly mean of at least 18 °C; an "
               "unheated building needs an engineered frost-protected design (ASCE 32 covers "
               "heated and unheated buildings) or a foundation below frost depth, with "
               "site-specific ground review."}}),
    "mech-power-transmission": ("A11", {
        "purpose": "Input motion and power transferred or transformed to deliver specified force "
                   "or torque, speed and travel at the load."}),
    "water-disinfection": ("A12", {
        "description": "Inactivating pathogens in drinking water: boiling, solar disinfection "
                       "(SODIS), chlorination and on-site hypochlorite generation, with "
                       "disinfectant of known strength, labelled, dated and stored away from food "
                       "and heat. Routine chlorination is unreliable against Cryptosporidium. A "
                       "chlorine residual protects stored water against recontamination; it does "
                       "not prove the water is safe. Each method needs evidence for the organisms "
                       "and water it is used on.",
        "purpose": "The validated microbial reduction for specified target organisms and water "
                   "conditions within the treatment system."}),
    "mech-machine-power": ("B02", {
        "name": "Provide machine drive power",
        "purpose": "The required drive output at the machine interface over the specified "
                   "starting and running duty."}),
    "san-greywater-treatment": ("B03", {
        "description": "Greywater and other wastewater treated to verified criteria for its "
                       "discharge or reuse route: by sewer to municipal treatment, an external "
                       "service handed over at the connection, or an approved on-site system "
                       "(settling, biological treatment such as a reed bed or aerobic unit, and "
                       "disinfection where the reuse requires it). Collection is "
                       "san-stream-separation.",
        "purpose": "A specified wastewater stream treated to verified criteria for its intended "
                   "discharge or reuse."}),
    "mob-safe-handling-transfer": ("B04", {
        "name": "Assist boarding and transfers",
        "description": "Ramps, rated aids and trained assistance for people with limited mobility "
                       "to board, transfer and alight. The journey itself is mob-passenger-access.",
        "purpose": "A person boards, transfers and alights with assistance suited to their needs "
                   "and the vehicle."}),
    "ctrl-condition-monitoring": ("B06", {
        "description": "Sensors, loggers and alarms that track temperature, humidity, CO2, water "
                       "level, flow, pump status or dissolved oxygen against set limits and alert "
                       "a designated person within the response time available; calibrated where "
                       "a decision depends on the reading, as for vaccines and medicines. "
                       "Notification is not automatic protection.",
        "purpose": "Defined abnormal conditions detected and an actionable alarm delivered to the "
                   "designated responder within the available response time."}),
    "mnt-fault-response": ("B07", {
        "description": "Faults repaired by competent people with safe isolation, or referred to a "
                       "qualified repairer; repaired equipment checked against its safety and "
                       "performance criteria and, where required, released by a qualified person "
                       "before use, with a note of the work; services restored after a disruption "
                       "the same way.",
        "purpose": "The specified function restored, its safety and performance criteria "
                   "verified and any required release obtained before return to service."}),
    "san-nutrient-recovery": ("B09", {
        "description": "Faecal sludge, compost from excreta and other human-derived products used "
                       "on land only after a process validated to reduce pathogens (composting "
                       "held at set temperatures for set times, prolonged storage), and only where "
                       "the material, its contaminants, the site and the crop meet the rules for "
                       "that material where it is used. Sewage sludge rules (EU Directive "
                       "86/278/EEC, US 40 CFR 503) apply to sewage sludge and are not assumed for "
                       "other materials. Untreated material is never applied. Urine is "
                       "san-urine-management.",
        "purpose": "An eligible treated material applied to an eligible site, only where the "
                   "material, exposure and regulatory criteria are verified."}),
}


def careful(g, code):
    """Safety-critical, or serving a medical category (graph._medical)."""
    cap = next(c for c in g["capabilities"] if c["code"] == code)
    if cap.get("safety_critical"):
        return True
    cats = {c["id"]: c["name"] for c in g["categories"]}
    need_cat = {n["code"]: cats.get(n.get("category_id")) for n in g["needs"]}
    return any(l["capability"] == code and (l.get("category") in MEDICAL
                                            or need_cat.get(l.get("need")) in MEDICAL)
               for l in g["links"])


def plan(g):
    caps = {c["code"]: c for c in g["capabilities"]}
    rows, problems, summary = [], [], {}
    for code, (ref, fields) in EDITS.items():
        c = caps.get(code)
        if c is None or c["status"] == "rejected":
            problems.append(f"{code}: missing or rejected")
            continue
        rec = cap_record(c)
        for k, v in fields.items():
            if k == "fm":
                fm = list(rec.get("failure_modes") or [])
                for start, new in v.items():
                    hit = [i for i, x in enumerate(fm) if x.startswith(start)]
                    if len(hit) != 1:
                        problems.append(f"{code}: failure mode {start!r} found {len(hit)} times")
                    else:
                        fm[hit[0]] = new
                rec["failure_modes"] = fm
            else:
                rec[k] = v
        rows.append(rec)
        summary[code] = {"ref": ref, "status": c["status"], "careful": careful(g, code),
                         "changed": sorted(fields), "before": {k: c.get(k) for k in fields
                                                               if k != "fm"}}
    return rows, problems, summary


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    rows, problems, summary = plan(g)
    groups = {}
    for code, s in summary.items():
        key = ("candidate" if s["status"] == "candidate" else
               "approved, careful: left for review" if s["careful"] else
               "approved: approved again")
        groups.setdefault(key, []).append(code)
    print("revision", g["graph_revision"], "| records", len(rows))
    for k, v in sorted(groups.items()):
        print(f"  {k}: {len(v)}: {', '.join(v)}")
    if "--show" in argv:
        recs = {r["code"]: r for r in rows}
        for code, s in summary.items():
            print(f"\n{code} [{s['ref']}] {s['status']}{' careful' if s['careful'] else ''}")
            for k in s["changed"]:
                if k == "fm":
                    continue
                print(f"  {k}:\n    was: {s['before'].get(k)}\n    now: {recs[code][k]}")
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    caps = {c["code"]: c for c in g["capabilities"]}
    for code, s in summary.items():
        if s["status"] == "approved":
            call(api, "POST", f"/graph/capabilities/{ids[code]}/decision", {
                "decision": "candidate", "decided_by": BY,
                "note": f"Reopened {DAY} for correction ({WHY}, finding {s['ref']})."})
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER,
        "summary": f"{WHY}: corrected definitions", "capabilities": rows})
    print("update", r["update_id"], r["counts"], r["skipped"])
    for code, s in summary.items():
        if s["status"] != "approved":
            continue
        if s["careful"]:
            call(api, "POST", f"/graph/capabilities/{ids[code]}/decision", {
                "decision": "candidate", "decided_by": BY,
                "note": (f"Corrected {DAY} in graph update {r['update_id']} ({WHY}, finding "
                         f"{s['ref']}); safety-critical or medical: awaiting the independent "
                         f"review of this revision and the maintainer's decision."
                         + previous(caps[code]))[:2000]})
        else:
            call(api, "POST", f"/graph/capabilities/{ids[code]}/decision", {
                "decision": "approved", "decided_by": BY,
                "note": (f"Approved again {DAY} by the maintainer with the corrections of graph "
                         f"update {r['update_id']} ({WHY}, finding {s['ref']})."
                         + previous(caps[code]))[:2000]})
    json.dump({"update_id": r["update_id"], "skipped": r["skipped"], "summary": summary},
              open(os.path.join(out, "done.json"), "w"), indent=1)
    return 2 if r["skipped"] else 0


def rollback(out, api):
    """Definitions and decisions back as they were in pre.json."""
    g = json.load(open(os.path.join(out, "pre.json")))
    done = json.load(open(os.path.join(out, "done.json")))
    caps = {c["code"]: c for c in g["capabilities"]}
    ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    by = f"{BY} (rollback)"
    for code in done["summary"]:
        call(api, "POST", f"/graph/capabilities/{ids[code]}/decision",
             {"decision": "candidate", "decided_by": by, "note": "rollback"})
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": by, "summary": f"rollback of update {done['update_id']}",
        "capabilities": [cap_record(caps[c]) for c in done["summary"]]})
    print("update", r["update_id"], r["counts"], r["skipped"])
    for code, s in done["summary"].items():
        c = caps[code]
        if c["status"] == "approved":
            call(api, "POST", f"/graph/capabilities/{ids[code]}/decision", {
                "decision": "approved", "decided_by": c.get("decided_by") or by,
                "note": c.get("decision_note") or "",
                "independent_check": c.get("independent_check")})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
