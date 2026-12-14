"""Semantic consolidation phase 3 (maintainer instruction 2026-12-14,
section 7): the corrected hierarchy shown on workshop, timber, food,
electricity and water.

    demonstrate.py EXPORT.json SOURCES.json TASKS.json OUT/ [--post API]
    demonstrate.py --rollback OUT/rollback.json API

    Need -> Capability map -> Capability -> Technology -> Engineering project

Capability records that were technologies become technology implementations
of the functional capability (same code where the meaning is the same), and
their designs realise them (implementations.technology, migration 030).
Composite records are retired into the capabilities they bundled. Routes of
other capabilities name the technologies they use, so one technology serves
several capabilities. Every retired record is rejected with a note naming
where its content went: its identifier, history and evidence stay. Evidence
about a retired record is copied to the record it now concerns, with the
original assessor in the basis.

Candidates only, except the CM-WORKSHOP map, reopened to replace W10 (agreed
by the maintainer). Approved records (the food technologies and their
designs, the WORKSHOP re-approval) are left to approve4.py. Every change
names what it replaces; a record changed since revision 2978 is refused.
Posts only with --post and no problems."""
import copy
import json
import os
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-14-corrections"))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-13-closeout"))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-13-qa"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "qa"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "app"))
import apply_qa  # noqa: E402  (NEED_FIELDS, CAP_FIELDS, private_names, call)
import corrections  # noqa: E402  (_cap_record, edit)
import mapqa  # noqa: E402
from acceptance import leaves  # noqa: E402

PROPOSED_BY = "Claude Code (claude-opus-5-5), semantic consolidation 2026-12-14"
WHY = "semantic consolidation phase 3 (maintainer instruction 2026-12-14, section 7)"
REVISION = 2978
DAY = "2026-12-14"


def previous(rec: dict) -> str:
    """The decision a new one replaces, carried into its note (approval history)."""
    if not rec.get("decided_by"):
        return ""
    return (f" Previous decision ({rec.get('status')}, {rec['decided_by']}, "
            f"{str(rec.get('decided_at') or '')[:10]}): {rec.get('decision_note') or ''}")

# ------------------------------------------------------------ technologies
# New technology implementations. "from" copies description, external
# dependencies, failure modes, bootstrap level and the safety flag of the
# capability record the technology was recorded as; keys given here win.

def tech(code, capability, name, pathway, maturity, src=None, **fields):
    return {"code": code, "capability": capability, "name": name, "pathway": pathway,
            "role": "baseline" if pathway == "purchase" else "candidate_implementation",
            "evidence_maturity": maturity, "from": src, **fields}


TECHNOLOGIES = [
    # Workshop
    tech("ws-mma-welding", "ws-metal-fabrication-welding", "Manual metal arc welding (stick)",
         "purchase", "E5", bootstrap_level="B5-B6",
         description="A flux-coated consumable electrode carries the arc to the work; the "
                     "flux shields the weld pool, so no shielding gas is needed.",
         external_dependencies=["coated electrodes",
                                "welding power source (an industrial product)"]),
    tech("ws-oxy-fuel-welding", "ws-metal-fabrication-welding",
         "Oxy-fuel welding, brazing and cutting", "purchase", "E5", bootstrap_level="B5-B6",
         description="A fuel-gas and oxygen flame melts the joint (welding) or a filler metal "
                     "below the parts' melting point (brazing); a cutting torch cuts steel by "
                     "oxidising it.",
         external_dependencies=["oxygen and fuel gas (acetylene or propane) in cylinders",
                                "filler rods and flux"]),
    tech("ws-cnc-plasma-cutting", "ws-metal-cutting-forming", "CNC plasma and torch cutting",
         "purchase", "E5", bootstrap_level="B4-B6",
         description="A plasma arc or oxy-fuel torch on a computer-controlled gantry cuts sheet "
                     "and plate to a drawn profile.",
         external_dependencies=["plasma cutter or oxy-fuel torch (industrial products)",
                                "motion controller electronics"]),
    tech("ws-manual-machining", "ws-machining", "Manual turning, milling and drilling",
         "purchase", "E5",
         description="Conventional machine tools (lathe, mill, shaper, drill press, grinder) "
                     "worked by hand to cut metal to a drawing."),
    tech("ws-cnc-machining", "ws-machining", "CNC milling and turning", "purchase", "E5",
         bootstrap_level="B5-B6",
         description="Machine tools whose axes a computer drives from a part program: repeat "
                     "and complex parts.",
         external_dependencies=["motors, drives and controller electronics", "CAM software"]),
    tech("ws-cnc-routing", "ws-woodworking", "CNC routing", "purchase", "E5",
         bootstrap_level="B5-B6",
         description="A spindle on a computer-controlled gantry cuts sheet and board along a "
                     "drawn path.",
         external_dependencies=["spindle or router, motors and controller electronics",
                                "cutters"]),
    tech("ws-laser-cutting", "ws-woodworking", "Laser cutting and engraving", "purchase", "E5",
         bootstrap_level="B6",
         description="A focused laser beam on a computer-controlled gantry cuts or engraves "
                     "thin sheet; a CO2 laser cuts timber, plywood, acrylic and card.",
         external_dependencies=["laser tube and power supply (industrial products)",
                                "fume extraction"]),
    tech("ws-parametric-cad", "ws-design-cad", "Parametric CAD", "other", "E5",
         bootstrap_level="B6",
         description="Parts and assemblies modelled with dimensions and constraints, from which "
                     "drawings, cut lists and machine paths are produced."),
    tech("ws-fdm-printing", "ws-digital-fabrication", "Fused-filament 3D printing", "purchase",
         "E5", bootstrap_level="B5-B6",
         description="Thermoplastic filament melted and laid down layer by layer from a sliced "
                     "model.",
         external_dependencies=["filament (an industrial product)",
                                "electronics, motors and controllers"]),
    # Electricity: the generation technologies keep the codes of the
    # capability records they were.
    tech("elec-solar-pv-generation", "elec-local-generation", "Solar photovoltaic generation",
         "purchase", "E5", "elec-solar-pv-generation",
         failure_modes=["low winter yield at high latitude: needs a second source or seasonal "
                        "storage"]),
    tech("elec-small-wind-generation", "elec-local-generation", "Small wind generation",
         "purchase", "E5", "elec-small-wind-generation"),
    tech("elec-micro-hydro-generation", "elec-local-generation",
         "Micro- and pico-hydro generation", "purchase", "E4", "elec-micro-hydro-generation",
         description="Turbines (Pelton, Turgo, crossflow, propeller) driven by water diverted "
                     "through a penstock, 5-100 kW (micro) or below 5 kW (pico); an electronic "
                     "load controller keeps the speed constant."),
    tech("elec-biomass-power", "elec-local-generation", "Biomass gasification power", "purchase",
         "E3", "elec-biomass-power"),
    tech("elec-engine-generation", "elec-local-generation", "Engine generator", "purchase", "E5",
         "elec-engine-generation"),
    tech("elec-battery-system", "elec-battery-storage",
         "Battery storage with charge control and inverter", "purchase", "E5",
         bootstrap_level="B6", safety_critical=True,
         description="A battery bank charged through a charge controller (PWM or MPPT) from the "
                     "supply or local generation, protected by a battery management system, "
                     "feeding loads through an inverter.",
         external_dependencies=["battery cells (industrial products)",
                                "power electronics (industrial products)"],
         failure_modes="elec-power-conversion-control"),
    tech("elec-energy-management", "elec-demand-management",
         "Automated load control and energy management", "other", "E4", bootstrap_level="B6",
         description="Controllers and software that switch, schedule or limit loads and storage "
                     "against the available supply, tariff or peak limits."),
    tech("elec-energy-metering", "elec-service-maintenance", "Electricity metering and monitoring",
         "purchase", "E5", bootstrap_level="B6",
         description="Meters and monitors that measure energy, power and power quality per "
                     "supply, circuit or load, for load assessment, fault finding and billing."),
    # Water
    tech("water-solar-pumping", "water-lifting", "Solar photovoltaic pumping", "purchase", "E5",
         bootstrap_level="B6",
         description="A PV array drives a pump directly or through a pump controller, storing "
                     "water rather than electricity.",
         external_dependencies=["PV modules and pump (industrial products)"]),
    tech("water-conventional-treatment", "water-treatment-selection",
         "Coagulation, flocculation, sedimentation and filtration", "other", "E4",
         "water-community-treatment",
         description="Treating water at a plant: coagulation, flocculation, sedimentation, "
                     "filtration and disinfection."),
    tech("water-adsorption-ion-exchange", "water-treatment-selection",
         "Adsorption and ion exchange", "purchase", "E5", safety_critical=True,
         description="Activated carbon or ion-exchange media remove specific dissolved "
                     "contaminants that filtration and disinfection leave.",
         external_dependencies=["activated carbon or ion-exchange resin (industrial products)",
                                "regeneration chemicals"]),
    # Food: the technologies keep their codes; their approved designs move in
    # approve4.py.
    tech("irrigation-control", "soil-water-management", "Irrigation scheduling and control",
         "other", "E5", "irrigation-control"),
    tech("food-hydroponics", "winter-protected-cultivation", "Hydroponics and vertical growing",
         "other", "E5", "food-hydroponics"),
    tech("food-aquaponics", "winter-protected-cultivation",
         "Aquaponics (fish and plants in one recirculating system)", "other", "E4",
         "food-aquaponics"),
    tech("food-growing-environment-control", "winter-protected-cultivation",
         "Growing environment monitoring and control", "other", "E5",
         "food-growing-environment-control"),
]

# ------------------------------------------------------------ realisations
# Existing implementations: field -> (value it replaces, new value).

def moved(old_cap, new_cap, technology):
    return {"capability": (old_cap, new_cap), "technology": (None, technology)}


def realises(capability, technology):
    return {"capability": (capability, capability), "technology": (None, technology)}


IMPLEMENTATIONS = {
    # Workshop
    "fab-commodity-welder": {
        "name": ("Purchased MIG/MMA welder, angle grinder and oxy-fuel set",
                 "Gas metal arc welding (MIG/MAG)"),
        "description": (
            "Commodity welding and cutting kit. No source attached: industrial commodity.",
            "A wire electrode fed continuously through the torch melts into the joint under a "
            "shielding gas. Bought welders are an industrial commodity; no source attached. "
            "Until 2026-12-14 this record was the bought kit (MIG/MMA welder, angle grinder, "
            "oxy-fuel set); manual metal arc and oxy-fuel are now technologies of their own."),
        "external_dependencies": ([], ["shielding gas", "wire electrode",
                                       "welding power source (an industrial product)"]),
    },
    "fab-ose-cnc-torch-table": moved("ws-metal-fabrication-welding", "ws-metal-cutting-forming",
                                     "ws-cnc-plasma-cutting"),
    "mach-gingery-bootstrap": realises("ws-machining", "ws-manual-machining"),
    "mach-purchase-new": realises("ws-machining", "ws-manual-machining"),
    "mach-salvage-recondition": realises("ws-machining", "ws-manual-machining"),
    "mach-milo-v2": realises("ws-machining", "ws-cnc-machining"),
    "mach-modulathe": realises("ws-machining", "ws-cnc-machining"),
    "mach-linuxcnc-retrofit": realises("ws-machining", "ws-cnc-machining"),
    "wood-maslow4-cnc": realises("ws-woodworking", "ws-cnc-routing"),
    "dfab-grbl": moved("ws-digital-fabrication", "ws-woodworking", "ws-cnc-routing"),
    "dfab-openbuilds-control": moved("ws-digital-fabrication", "ws-woodworking", "ws-cnc-routing"),
    "dfab-smoothieware": moved("ws-digital-fabrication", "ws-woodworking", "ws-cnc-routing"),
    "dfab-meerk40t": moved("ws-digital-fabrication", "ws-woodworking", "ws-laser-cutting"),
    "dfab-reprap-prusa": realises("ws-digital-fabrication", "ws-fdm-printing"),
    "dfab-ose-d3d": realises("ws-digital-fabrication", "ws-fdm-printing"),
    "dfab-klipper": realises("ws-digital-fabrication", "ws-fdm-printing"),
    "cad-freecad": realises("ws-design-cad", "ws-parametric-cad"),
    "cad-openscad": realises("ws-design-cad", "ws-parametric-cad"),
    # Electricity
    "elec-ose-pv-line": moved("elec-solar-pv-generation", "elec-local-generation",
                              "elec-solar-pv-generation"),
    "elec-shs-iec-quality-verified": moved("elec-solar-pv-generation", "elec-local-generation",
                                           "elec-solar-pv-generation"),
    "elec-uverter": moved("elec-power-conversion-control", "elec-local-generation",
                          "elec-solar-pv-generation"),
    **{c: moved("elec-small-wind-generation", "elec-local-generation",
                "elec-small-wind-generation")
       for c in ("elec-ose-tiva", "elec-piggott-axial-flux-turbine", "elec-zoetrope-vawt")},
    **{c: moved("elec-micro-hydro-generation", "elec-local-generation",
                "elec-micro-hydro-generation")
       for c in ("elec-micro-hydro-practical-action", "elec-seeed-turgo", "elec-watershed-model")},
    "elec-gek-gasifier": moved("elec-biomass-power", "elec-local-generation",
                               "elec-biomass-power"),
    "elec-libresolar-bms-c1": realises("elec-battery-storage", "elec-battery-system"),
    **{c: moved("elec-power-conversion-control", "elec-battery-storage", "elec-battery-system")
       for c in ("elec-libresolar-mppt-2420-hc", "elec-green-energy-yakmoh",
                 "elec-ossi-inverter")},
    "elec-openems": moved("elec-power-conversion-control", "elec-demand-management",
                          "elec-energy-management"),
    "elec-emonpi2": moved("elec-metering-payment", "elec-service-maintenance",
                          "elec-energy-metering"),
    "elec-opensmartmeter": moved("elec-metering-payment", "elec-service-maintenance",
                                 "elec-energy-metering"),
    "elec-openpaygo-token": moved("elec-metering-payment", "exc-settlement", None),
    "elec-openinverter-stm32-sine": moved("elec-power-conversion-control",
                                          "trans-electric-drive-control", None),
    "elec-mk28hw-pump-controller": moved("elec-power-conversion-control", "water-lifting",
                                         "water-solar-pumping"),
    "elec-rivimey-solarpump": moved("elec-power-conversion-control", "water-lifting",
                                    "water-solar-pumping"),
    "pump-solar-steve-instructable": realises("water-lifting", "water-solar-pumping"),
    # Water
    "biosand-filter-concrete": {
        "name": ("Concrete biosand filter (CAWST design)", "Biosand filtration"),
        "description": (
            "An intermittently operated household slow-sand filter in a concrete body cast in a "
            "steel mould, with a biological layer on the sand.",
            "An intermittently operated household slow-sand filter with a biological layer on "
            "the sand. The common body is concrete cast in a steel mould (the CAWST design, "
            "water-cawst-biosand-v10)."),
    },
    "water-cawst-biosand-v10": moved("water-household-treatment", "water-filtration",
                                     "biosand-filter-concrete"),
    "water-ceramic-pot-filter": moved("water-household-treatment", "water-filtration",
                                      "ceramic-pot-filter"),
    "water-potpress": moved("water-household-treatment", "water-filtration",
                            "ceramic-pot-filter"),
    "water-aguaclara-design": moved("water-community-treatment", "water-treatment-selection",
                                    "water-conventional-treatment"),
    "water-watertap": moved("water-community-treatment", "water-treatment-selection",
                            "water-conventional-treatment"),
    "water-usepa-treatment-models": moved("water-community-treatment",
                                          "water-treatment-selection",
                                          "water-adsorption-ion-exchange"),
    # Food (candidates)
    "irr-sip": moved("irrigation-control", "soil-water-management", "irrigation-control"),
    "irr-irrigation-unlimited": moved("irrigation-control", "soil-water-management",
                                      "irrigation-control"),
}

# --------------------------------------------------------- capability records
# Candidates only: field -> (value it replaces, new value); a callable
# derives the new value. "routes" changes name the routes, in order:
# {route name: {field: new value}}.

MECH = "ws-mechanical-maintenance"
LIFTING = [  # ws-mechanical-maintenance failure modes that concern doing the work
    "Crush from falling, drifting or overturned suspended loads; working under suspended loads",
    "Overload beyond rated capacity; jack collapse on uneven/unstable base; load slipping off "
    "the jack",
    "Hydraulic overtravel without positive stop; loads left unsupported on jacks (crib/block at "
    "once after raising)",
    "Press point-of-operation crush; unverified or uncertified presence-sensing (PSDI) safety "
    "systems",
    "Uncontrolled hazardous energy (hydraulic, pneumatic, mechanical, gravitational) during "
    "maintenance - LOTO required",
    "Rigging failure: sling wear, deformation, overload (wire rope, chain, synthetic webbing); "
    "hook damage",
    "Overhead/gantry crane structural and mechanical failure",
    "Overturning of mobile lifting equipment; contact with overhead power lines"]
DRIVES = [  # ... and those that concern bearings and gearboxes
    "Bearing failure modes: spalling (surface/subsurface fatigue), abrasive wear, corrosion, "
    "brinelling, electrical erosion, contamination denting (ISO 15243)",
    "Gearbox failure: bearing axial cracking (~70% of failures) and gear tooth wear/spalling "
    "(~26%) per NREL dataset"]


def _plus(items):
    return lambda old: old + [x for x in items if x not in old]


CAPABILITIES = {
    "ws-metal-fabrication-welding": {
        "name": ("Join metal: fasteners, brazing and welding", "Join metal components")},
    "ws-machining": {
        "name": ("Machining: turning, milling, drilling and grinding",
                 "Make precise turned, milled and ground parts"),
        "description": (
            "Machine tools that make precise round and flat parts: lathe, mill, shaper, drill "
            "press, grinders. Production library CAP01 (machine tools).",
            "Precise round and flat parts made to a drawing by turning, milling, drilling or "
            "grinding, in a local shop or by a regional machine shop. Production library CAP01 "
            "(machine tools)."),
        "routes": {"Restored manual machine tools": {"implementation": "ws-manual-machining"},
                   "CNC where justified by recorded demand":
                       {"implementation": "ws-cnc-machining"}}},
    "ws-woodworking": {
        "name": ("Woodworking: cutting and shaping timber stock", "Cut and shape timber parts"),
        "description": (
            "Sawing, planing, joinery and turning timber stock into parts. Log conversion and "
            "drying are under CM-TIMBER (production library CAP04). Production library CAP04 "
            "(timber conversion) and CAP03 (joining).",
            "Timber stock cut, planed, jointed and shaped into parts by hand, with power tools or "
            "machines, or by a service. Log conversion and drying are under CM-TIMBER "
            "(production library CAP04). Production library CAP04 (timber conversion) and CAP03 "
            "(joining).")},
    "ws-hand-tools-fastening": {
        "name": ("Hand tools, fastening and finishing", "Assemble, fasten and finish parts"),
        "description": (
            "Hand tools, clamps, fasteners, riveting, gluing, finishing. Production library "
            "CAP03 (hand tools, joining finishing).",
            "Parts assembled, fastened (screws, bolts, rivets, joinery, adhesives) and finished "
            "into a usable product. Production library CAP03 (hand tools, joining finishing).")},
    "ws-casting-forging": {
        "name": ("Casting, forging and heat treatment",
                 "Form metal parts by casting and hot working"),
        "description": (
            "Melting and casting aluminium and other metals, blacksmithing and heat treating "
            "tool steel. Production library CAP06.",
            "Metal parts and tools formed by casting molten metal or by hot working, and tool "
            "steel heat treated. Production library CAP06.")},
    "ws-digital-fabrication": {
        "name": ("Digital fabrication (3D printing, CNC routing, laser cutting)",
                 "Make small plastic parts, jigs and spares"),
        "description": (
            "Computer-controlled machines that make parts from CAD: FDM printers, CNC routers "
            "and mills, laser cutters, and their controller firmware.",
            "Small plastic parts, jigs, fixtures and spares made to a drawing or model: printed, "
            "moulded or machined locally, or bought. CNC routing and laser cutting are "
            "technologies of ws-woodworking, CNC machining of ws-machining."),
        "external_dependencies": (["electronics, motors and controllers",
                                   "filament or sheet stock"], [])},
    "ws-design-cad": {
        "routes": {"Parametric CAD": {"implementation": "ws-parametric-cad"}}},
    "mnt-fault-response": {
        "failure_modes": (["work without isolation", "work outside recorded competence"],
                          _plus(LIFTING)),
        "external_dependencies": ([], ["rigging hardware (slings, hooks) and blocking or "
                                       "cribbing for lifting"])},
    "mech-power-transmission": {
        "failure_modes": (None, _plus(DRIVES)),
        "external_dependencies": (None, _plus([
            "lubricants and clean service conditions for bearings and gearboxes"]))},
    "elec-local-generation": {
        "description": (
            "On-site generation sized against measured demand and compared with purchased grid "
            "service: solar PV, an engine generator, small wind, micro-hydro or biomass "
            "gasification, each its own capability (any one of the generation group). Not "
            "mandatory with a grid supply.",
            "On-site generation sized against measured demand and compared with purchased grid "
            "service: solar PV, an engine generator, small wind, micro-hydro or biomass "
            "gasification, each a technology of this capability. Not mandatory with a grid "
            "supply."),
        "routes": {
            "Solar PV": {"implementation": "elec-solar-pv-generation", "note": ""},
            "Engine generator": {"implementation": "elec-engine-generation", "note": ""},
            "Small wind where the wind resource exists":
                {"implementation": "elec-small-wind-generation", "note": ""},
            "Micro-hydro where a water resource exists":
                {"implementation": "elec-micro-hydro-generation", "note": ""},
            "Biomass gasification": {"implementation": "elec-biomass-power", "note": ""}}},
    "elec-battery-storage": {
        "routes": {
            "Battery and inverter": {"implementation": "elec-battery-system"},
            "Permitted generator": {
                "implementation": "elec-engine-generation",
                "note": "Portable for selected loads, or fixed with a transfer switch."},
            "Hired generator": {"implementation": "elec-engine-generation", "note": ""}}},
    "elec-demand-management": {
        "routes": {"Automated load control": {"implementation": "elec-energy-management"}}},
    "elec-service-maintenance": {
        "routes": {"Inspection and metering": {"implementation": "elec-energy-metering"}}},
    "elec-load-assessment": {
        "routes": {"Plug-in and clamp metering": {"implementation": "elec-energy-metering"}}},
    "water-treatment-selection": {
        "routes": {"Contaminant-specific removal":
                   {"implementation": "water-adsorption-ion-exchange"}}},
}

# ------------------------------------------------------------ retired records
SUPERSEDED = f"Superseded {DAY} (semantic consolidation, maintainer instruction {DAY}): "
RETIRE = {
    **{c: SUPERSEDED + f"a technology, now implementation {c} of elec-local-generation; its "
                       "designs realise it there. The record is kept for its history."
       for c in ("elec-solar-pv-generation", "elec-small-wind-generation",
                 "elec-micro-hydro-generation", "elec-biomass-power")},
    "elec-engine-generation": SUPERSEDED + "a technology, now implementation "
        "elec-engine-generation of elec-local-generation, which the generator routes of "
        "elec-battery-storage use. The record is kept for its history.",
    "elec-power-conversion-control": SUPERSEDED + "charge control, inversion and battery "
        "management are technology elec-battery-system of elec-battery-storage; energy "
        "management is elec-energy-management of elec-demand-management; the pump controllers "
        "realise water-solar-pumping (water-lifting); the motor inverter moved to "
        "trans-electric-drive-control; the PV micro-inverter realises elec-solar-pv-generation. "
        "The record is kept for its history and evidence.",
    "elec-metering-payment": SUPERSEDED + "a composite. Metering is technology "
        "elec-energy-metering of elec-service-maintenance (also a route of "
        "elec-load-assessment); the prepaid token moved to exc-settlement. The record is kept "
        "for its history.",
    "irrigation-control": SUPERSEDED + "a technology, now implementation irrigation-control of "
        "soil-water-management; its designs realise it there. The record is kept for its "
        "history.",
    "water-household-treatment": SUPERSEDED + "a composite of treatment selection, filtration, "
        "disinfection and storage. Its designs realise biosand-filter-concrete and "
        "ceramic-pot-filter under water-filtration; its evidence was copied to them. The record "
        "is kept for its history and evidence.",
    "water-community-treatment": SUPERSEDED + "a composite. Technologies "
        "water-conventional-treatment and water-adsorption-ion-exchange of "
        "water-treatment-selection hold its design tools and evidence. The record is kept for "
        "its history.",
    MECH: SUPERSEDED + "a composite. CM-WORKSHOP W10 is now mnt-fault-response; its lifting and "
        "hazardous-energy failure modes went to mnt-fault-response, its bearing and gearbox "
        "failure modes to mech-power-transmission. The record is kept for its history and "
        "evidence.",
}

# Edges touching a retired record: these carry over to the record that now
# holds the function, with the fields given; every other one is rejected.
REPOINT = {
    ("off-grid-cold-storage", "elec-solar-pv-generation"):
        ("off-grid-cold-storage", "elec-local-generation", {}),
    ("comms-site-network", "elec-power-conversion-control"):
        ("comms-site-network", "elec-battery-storage", {}),
    ("shel-ventilation-moisture", "elec-power-conversion-control"):
        ("shel-ventilation-moisture", "elec-demand-management", {}),
    ("ws-metal-fabrication-welding", "elec-power-conversion-control"):
        ("ws-metal-fabrication-welding", "elec-supply-access", {}),
    ("shel-indoor-climate-control", "elec-metering-payment"):
        ("shel-indoor-climate-control", "elec-service-maintenance", {}),
    ("water-household-treatment", "safe-water-storage"):
        ("water-treatment-selection", "safe-water-storage", {}),
    **{(c, MECH): (c, "mnt-fault-response", {})
       for c in ("farm-traction-earthmoving", "food-farm-tools-self-build", "mat-item-recovery",
                 "mob-equipment-maintenance", "shr-availability-condition")},
    (MECH, "mech-power-transmission"):
        ("mnt-fault-response", "mech-power-transmission", {"condition": "mechanical repairs"}),
    (MECH, "ws-metrology"):
        ("mnt-fault-response", "ws-metrology",
         {"condition": "mechanical repairs in the workshop"}),
    (MECH, "ws-workshop-handling-storage"):
        ("mnt-fault-response", "ws-workshop-handling-storage",
         {"condition": "mechanical repairs in the workshop"}),
}

LINKS = [
    {"capability": "mnt-fault-response", "category": "Fabrication and tools",
     "need": "local-make-and-repair", "relevance": "required",
     "note": "CM-WORKSHOP W10: repairs to the workshop's own machines and tools.",
     "state": "INFERRED"},
]

# Assessments of a retired record copied to the record they now concern:
# (capability, attribute, source or None) -> implementation.
ASSESSMENTS = {
    ("elec-biomass-power", "name_gek_designation", None): "elec-gek-gasifier",
    ("elec-biomass-power", "mechanism", None): "elec-biomass-power",
    ("elec-biomass-power", "implementation", None): "elec-gek-gasifier",
    ("elec-biomass-power", "field_deployment", None): "elec-gek-gasifier",
    ("elec-biomass-power", "dispatchability", None): "elec-biomass-power",
    ("elec-biomass-power", "hazard_co", None): "elec-biomass-power",
    ("elec-biomass-power", "hazard_tar", None): "elec-biomass-power",
    ("elec-biomass-power", "hazard_fire", None): "elec-biomass-power",
    ("elec-power-conversion-control", "safety_critical", None): "elec-battery-system",
    ("water-community-treatment", "evidence_maturity", None): "water-conventional-treatment",
    ("water-community-treatment", "purpose", None): "water-conventional-treatment",
    ("water-community-treatment", "requires.water-quality-testing", None):
        "water-conventional-treatment",
    ("water-community-treatment", "requires.water-distribution", None):
        "water-conventional-treatment",
    ("water-community-treatment", "hazards", None): "water-conventional-treatment",
    ("water-community-treatment", "implementation.water-aguaclara-design", None):
        "water-aguaclara-design",
    ("water-community-treatment", "implementation.water-usepa-treatment-models", None):
        "water-usepa-treatment-models",
    ("water-community-treatment", "implementation.water-watertap", None): "water-watertap",
    ("water-household-treatment", "validation.field-deployment", None): "biosand-filter-concrete",
    ("water-household-treatment", "validation.pathogen-removal", None): "biosand-filter-concrete",
    ("water-household-treatment", "threshold.loading-rate", None): "water-cawst-biosand-v10",
    ("water-household-treatment", "threshold.source-turbidity", None): "water-cawst-biosand-v10",
    ("water-household-treatment", "operational.pause-period", None): "water-cawst-biosand-v10",
    ("water-household-treatment", "hazard.chlorine-incompatibility", None):
        "water-cawst-biosand-v10",
    ("water-household-treatment", "hazard.recontamination", None): "water-cawst-biosand-v10",
    ("water-household-treatment", "hazard.no-residual-protection", None):
        "water-cawst-biosand-v10",
    ("water-household-treatment", "validation.no-complete-removal", None):
        "water-cawst-biosand-v10",
    ("water-household-treatment", "validation.ceramic-removal", None): "ceramic-pot-filter",
    ("water-household-treatment", "cost.ceramic", None): "ceramic-pot-filter",
}
# Not copied: evidence-maturity assessments of the household-treatment
# composite (E4 for biosand from a review, E1-E2 for PotPress) would change
# the supported level of existing records; the maintainer decides.

# CM-WORKSHOP: W10 becomes mnt-fault-response in the node and every rule.
WORKSHOP = "CM-WORKSHOP"
W10_NOTE = ("Limited scope at minimum level: manufacturer requirements, isolation, competency.",
            "Repairs to the workshop's own machines and tools; limited scope at minimum level: "
            "manufacturer requirements, isolation, competency.")
IMPL_FIELDS = ("code", "name", "description", "pathway", "role", "project_id", "licence_class",
               "safety_critical", "comparison", "requires", "external_dependencies",
               "failure_modes")


# ------------------------------------------------------------------ build

def impl_record(i: dict, source_keys: dict[int, str]) -> dict:
    """An implementation as ImplementationIn takes it, from its export row."""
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


def demonstrated(export: dict, sources: list[dict]) -> tuple[dict, list, dict, list[str]]:
    g = copy.deepcopy(export)
    problems: list[str] = []
    if g.get("graph_revision") not in (REVISION, None):
        print(f"note: export at revision {g.get('graph_revision')}, written against {REVISION}")
    source_keys = {s["id"]: s["key"] for s in sources}
    caps = {c["code"]: c for c in g["capabilities"]}
    impls = {i["code"]: i for i in g["implementations"]}
    needs = {(n.get("map") or {}).get("key"): n for n in g["needs"] if n.get("map")}
    cats = {c["id"]: c["name"] for c in g["categories"]}

    # Technologies.
    impl_rows = []
    for t in TECHNOLOGIES:
        t = dict(t)
        src = t.pop("from")
        if t["code"] in impls:
            problems.append(f"implementation {t['code']} already exists")
            continue
        if caps.get(t["capability"], {}).get("status") not in ("candidate", "approved"):
            problems.append(f"{t['code']}: no usable capability {t['capability']}")
            continue
        if src:
            c = caps.get(src)
            if c is None or c["status"] != "candidate" and src not in (
                    "food-hydroponics", "food-aquaponics", "food-growing-environment-control"):
                problems.append(f"{t['code']}: source record {src} missing or decided")
                continue
            t.setdefault("description", c["description"])
            t.setdefault("external_dependencies", list(c["external_dependencies"] or []))
            t.setdefault("failure_modes", list(c["failure_modes"] or []))
            t.setdefault("bootstrap_level", None if c.get("bootstrap") in (None, "unknown")
                         else c["bootstrap"])
            t.setdefault("safety_critical", c["safety_critical"])
        if isinstance(t.get("failure_modes"), str):
            t["failure_modes"] = list(caps[t["failure_modes"]]["failure_modes"])
        rec = {"comparison": {}, "requires": {}, "external_dependencies": [],
               "failure_modes": [], "safety_critical": False, "licence_class": "unknown",
               "project_id": None, "technology": None, "validation": {}, **t}
        impl_rows.append(rec)
        g["implementations"].append({
            **rec, "status": "candidate", "bootstrap": rec.get("bootstrap_level") or "unknown",
            "evidence_maturity": {"claimed": rec["evidence_maturity"], "supported": None,
                                  "state": "unverified", "level": 0}})
        impls[rec["code"]] = g["implementations"][-1]
    new_codes = {t["code"] for t in TECHNOLOGIES}

    # Realisations and moves.
    for code, changes in IMPLEMENTATIONS.items():
        i = impls.get(code)
        if i is None or i["status"] != "candidate":
            problems.append(f"implementation {code}: {'missing' if i is None else i['status']}; "
                            "only candidates change here")
            continue
        rec = impl_record(i, source_keys)
        for field, (old, new) in changes.items():
            if rec.get(field) != old:
                problems.append(f"implementation {code} {field} is not as written: "
                                f"{str(rec.get(field))[:60]!r}")
                continue
            rec[field] = copy.deepcopy(new)
            i[field] = copy.deepcopy(new)
        tc = rec.get("technology")
        if tc and not (tc in new_codes or (impls.get(tc) and not impls[tc].get("technology"))):
            problems.append(f"implementation {code}: technology {tc} is not a technology")
        impl_rows.append(rec)

    # Capability records.
    cap_rows = []
    for code, changes in CAPABILITIES.items():
        cap = caps.get(code)
        if cap is None or cap["status"] != "candidate":
            problems.append(f"{code}: {'missing' if cap is None else cap['status']}; "
                            "only candidates change here")
            continue
        for field, change in changes.items():
            if field == "routes":
                routes = {r["name"]: r for r in cap.get("routes") or []}
                for name, new in change.items():
                    if name not in routes:
                        problems.append(f"{code}: no route {name!r}")
                    elif routes[name].get("implementation"):
                        problems.append(f"{code} route {name!r} already names "
                                        f"{routes[name]['implementation']}")
                    else:
                        routes[name].update(new)
                continue
            old, new = change
            current = cap.get(field)
            if old is not None and current != old:
                problems.append(f"{code} {field} is not as written: {str(current)[:60]!r}")
                continue
            cap[field] = new(list(current or [])) if callable(new) else copy.deepcopy(new)
        cap_rows.append(corrections._cap_record(cap))

    # Retired records: nothing usable may stay on them.
    for code in RETIRE:
        c = caps.get(code)
        if c is None or c["status"] != "candidate":
            problems.append(f"retire {code}: {'missing' if c is None else c['status']}")
            continue
        left = [i["code"] for i in g["implementations"] if i["capability"] == code
                and i["status"] != "rejected"]
        if left:
            problems.append(f"retire {code}: implementations still on it: {left}")
        for n in g["needs"]:
            if code in json.dumps(n.get("map") or {}) and (n.get("map") or {}).get("key") != WORKSHOP:
                problems.append(f"retire {code}: named in map {n['map'].get('key')}")

    # Edges.
    reject_edges, deps = [], []
    existing = {(d["capability"], d["requires"]) for d in g["dependencies"]}
    for d in list(g["dependencies"]):
        key = (d["capability"], d["requires"])
        if not (set(key) & set(RETIRE)):
            continue
        if key in REPOINT:
            cap_, req, over = REPOINT[key]
            if (cap_, req) in existing:
                problems.append(f"repoint {key}: {cap_} -> {req} already exists")
            else:
                new = {k: d.get(k) for k in corrections.DEP_FIELDS}
                new.update({"capability": cap_, "requires": req, **over})
                deps.append(new)
                g["dependencies"].append(new)
                existing.add((cap_, req))
            why = f"carried over to {cap_} -> {req}"
        else:
            why = "retired with it"
        gone = sorted(set(key) & set(RETIRE))[0]
        reject_edges.append({"capability": key[0], "requires": key[1],
                             "note": f"{gone} retired {DAY} (semantic consolidation): {why}."})
        g["dependencies"].remove(d)
    for key in REPOINT:
        if not any(e["capability"] == key[0] and e["requires"] == key[1] for e in reject_edges):
            problems.append(f"repoint {key}: no such active edge")

    # Links.
    for x in LINKS:
        if any(y["capability"] == x["capability"] and y["need"] == x["need"]
               and y["category"] == x["category"] for y in g["links"]):
            problems.append(f"link {x['capability']} -> {x['need']} already exists")
        g["links"].append({**x, "source": None, "locator": ""})
    g["links"] = [x for x in g["links"] if x["capability"] not in RETIRE]

    # Assessments.
    assessments = []
    for (subject, attribute, source), target in ASSESSMENTS.items():
        hit = [a for a in g["assessments"] if a["subject"] == subject
               and a["attribute"] == attribute and (source is None or a["source"] == source)]
        if len(hit) != 1:
            problems.append(f"assessment {subject} {attribute}: {len(hit)} found")
            continue
        a = hit[0]
        basis = (f"Carried from the assessment of capability {subject} by {a['assessor']} "
                 f"({DAY}, semantic consolidation). {a.get('basis') or ''}").strip()
        new = {"subject_type": "implementation", "subject": target, "attribute": attribute,
               "value": a["value"], "state": a["state"], "source": a["source"],
               "locator": a.get("locator") or "", "excerpt": (a.get("excerpt") or "")[:300],
               "basis": basis[:1000]}
        assessments.append(new)
        g["assessments"].append({**new, "assessor": PROPOSED_BY})

    # Retire.
    for code in RETIRE:
        if code in caps:
            caps[code]["status"] = "rejected"
    g["capabilities"] = [c for c in g["capabilities"] if c["status"] != "rejected"]

    # CM-WORKSHOP: W10.
    need = needs.get(WORKSHOP)
    export_need = copy.deepcopy(need) if need else {}
    map_update = None
    if need is None or need["status"] != "approved":
        problems.append(f"{WORKSHOP}: {need and need['status']}; expected approved")
    else:
        m = need["map"]
        text = json.dumps(m)
        if text.count(f'"{MECH}"') != 4:
            problems.append(f"{WORKSHOP}: {MECH} named {text.count(MECH)} times, expected 4")
        corrections.edit(need, (WORKSHOP, "node", "W10", MECH, {"capability": "mnt-fault-response"},
                                *W10_NOTE), problems)

        def swap(x):
            if isinstance(x, str):
                return "mnt-fault-response" if x == MECH else x
            if isinstance(x, list):
                return [swap(y) for y in x]
            if isinstance(x, dict):
                return {k: swap(v) for k, v in x.items()}
            return x
        for r in m["rules"]:
            r["expr"] = swap(r["expr"])
        if MECH in json.dumps(m):
            problems.append(f"{WORKSHOP}: {MECH} still named")
        keys = {n["key"] for n in m["nodes"]} | {n["capability"] for n in m["nodes"]}
        for r in m["rules"]:
            for leaf in leaves(r["expr"]):
                if leaf not in keys:
                    problems.append(f"{WORKSHOP} {r['level']}: {leaf} is not a node")
        need["status"] = "candidate"
        row = {k: need.get(k) for k in apply_qa.NEED_FIELDS if need.get(k) is not None}
        row["category"] = cats[need["category_id"]]
        row["map"] = m
        map_update = {"origin": "maintainer", "proposed_by": PROPOSED_BY,
                      "summary": f"{WHY}: {WORKSHOP} W10 is mnt-fault-response",
                      "needs": [row]}

    updates = [{"origin": "maintainer", "proposed_by": PROPOSED_BY,
                "summary": f"{WHY}: technologies, realisations, capability records, links, "
                           "dependencies and evidence",
                "capabilities": cap_rows, "links": [dict(x) for x in LINKS],
                "dependencies": deps, "implementations": impl_rows,
                "assessments": assessments}]
    if map_update:
        updates.append(map_update)
    decisions = {"reject_edges": reject_edges,
                 "retire": [{"capability": c, "note": n} for c, n in RETIRE.items()],
                 "reopen": [{"map": WORKSHOP, "need": need["code"] if need else None,
                             "record": {k: export_need.get(k) for k in (
                                 "status", "decided_by", "decided_at", "decision_note")}}]}
    return g, updates, decisions, problems


# --------------------------------------------------------------- rollback

def rollback(export: dict, updates: list[dict], decisions: dict, sources: list[dict]) -> dict:
    source_keys = {s["id"]: s["key"] for s in sources}
    cats = {c["id"]: c["name"] for c in export["categories"]}
    needs = {n["code"]: n for n in export["needs"]}
    caps = {c["code"]: c for c in export["capabilities"]}
    impls = {i["code"]: i for i in export["implementations"]}
    old = {"origin": "maintainer", "proposed_by": f"{PROPOSED_BY} (rollback)",
           "summary": f"{WHY}: rollback to revision {export.get('graph_revision')}",
           "needs": [], "capabilities": [], "implementations": []}
    reject = {"implementations": [], "dependencies": [], "links": []}
    for u in updates:
        for n in u.get("needs", []):
            row = {k: needs[n["code"]].get(k) for k in apply_qa.NEED_FIELDS
                   if needs[n["code"]].get(k) is not None}
            old["needs"].append({**row, "category": cats[needs[n["code"]]["category_id"]],
                                 "map": needs[n["code"]]["map"]})
        old["capabilities"] += [corrections._cap_record(caps[c["code"]])
                                for c in u.get("capabilities", [])]
        for i in u.get("implementations", []):
            if i["code"] in impls:
                old["implementations"].append(impl_record(impls[i["code"]], source_keys))
            else:
                reject["implementations"].append(i["code"])
        reject["dependencies"] += [[d["capability"], d["requires"]]
                                   for d in u.get("dependencies", [])]
        reject["links"] += [[x["capability"], x["need"], x["category"]]
                            for x in u.get("links", [])]
    # Realisations first lose their technology, then the technologies go.
    old["implementations"].sort(key=lambda i: i["code"] in reject["implementations"])
    return {"updates": [old], "reject": reject,
            "restore_edges": [[e["capability"], e["requires"]]
                              for e in decisions["reject_edges"]],
            "reopen_capabilities": [r["capability"] for r in decisions["retire"]],
            "note": "Copied assessments stay (claims on the records, with their basis); the "
                    "rolled-back CM-WORKSHOP map stays a candidate until approved again."}


def _edge_id(api, ids, cap, req, status=None):
    rec = apply_qa.call(api, "GET", f"/graph/capabilities/{ids[req]}")
    hit = [x for x in rec["required_by"] if x["capability"] == cap
           and (status is None or x["status"] == status)]
    return [x["id"] for x in hit]


def post_rollback(api: str, rb: dict) -> None:
    by, note = f"{PROPOSED_BY} (rollback)", f"rollback of the {DAY} demonstration"
    ids = {c["code"]: c["id"] for c in apply_qa.call(api, "GET", "/graph/capabilities")}
    for code in rb["reopen_capabilities"]:
        print("reopen", code, apply_qa.call(api, "POST", f"/graph/capabilities/{ids[code]}/decision",
                                            {"decision": "candidate", "note": note,
                                             "decided_by": by}))
    for u in rb["updates"]:
        print(u["summary"], apply_qa.call(api, "POST", "/graph/updates", u)["counts"])
    impl_ids = {i["code"]: i["id"] for i in apply_qa.call(
        api, "GET", "/graph/export?candidates=true")["implementations"]}
    for code in rb["reject"]["implementations"]:
        print("reject", code, apply_qa.call(api, "POST", f"/graph/implementations/{impl_ids[code]}"
                                            "/decision", {"decision": "rejected", "note": note,
                                                          "decided_by": by}))
    for cap, req in rb["reject"]["dependencies"]:
        for i in _edge_id(api, ids, cap, req, "active"):
            print("reject", cap, "->", req, apply_qa.call(
                api, "POST", f"/graph/dependencies/{i}/decision",
                {"decision": "rejected", "note": note, "decided_by": by}))
    for cap, req in rb["restore_edges"]:
        for i in _edge_id(api, ids, cap, req, "rejected"):
            print("restore", cap, "->", req, apply_qa.call(
                api, "POST", f"/graph/dependencies/{i}/decision",
                {"decision": "approved", "note": note, "decided_by": by}))
    for cap, need, category in rb["reject"]["links"]:
        rec = apply_qa.call(api, "GET", f"/graph/capabilities/{ids[cap]}")
        for x in rec["serves"]:
            if x["need"] == need and x["category"] == category:
                print("reject link", cap, "->", need, apply_qa.call(
                    api, "POST", f"/graph/links/{x['id']}/decision",
                    {"decision": "rejected", "note": note, "decided_by": by}))
    print(rb["note"])


# ------------------------------------------------------------------- post

def post(api: str, export: dict, updates: list[dict], decisions: dict) -> list[str]:
    skipped = []
    by_code = {c["code"]: c for c in export["capabilities"]}
    ids = {c["code"]: c["id"] for c in export["capabilities"]}
    need_ids = {}
    for r in decisions["reopen"]:
        # Export needs carry no id: find it by code.
        for n in apply_qa.call(api, "GET", "/graph/needs"):
            if n["code"] == r["need"]:
                need_ids[r["need"]] = n["id"]
    first, rest = updates[0], updates[1:]
    result = apply_qa.call(api, "POST", "/graph/updates", first)
    skipped += [f"{first['summary']}: {s}" for s in result["skipped"]]
    print(first["summary"], result["counts"])
    for r in decisions["reopen"]:
        print("reopen", r["map"], apply_qa.call(
            api, "POST", f"/graph/needs/{need_ids[r['need']]}/decision",
            {"decision": "candidate", "decided_by": PROPOSED_BY,
             "note": (f"Reopened {DAY} to replace W10 (ws-mechanical-maintenance, a composite) "
                      "with mnt-fault-response (semantic consolidation phase 3, agreed by the "
                      "maintainer); for approval again." + previous(r["record"]))[:2000]}))
    for u in rest:
        result = apply_qa.call(api, "POST", "/graph/updates", u)
        skipped += [f"{u['summary']}: {s}" for s in result["skipped"]]
        print(u["summary"], result["counts"])
    for e in decisions["reject_edges"]:
        hit = _edge_id(api, ids, e["capability"], e["requires"], "active")
        for i in hit:
            apply_qa.call(api, "POST", f"/graph/dependencies/{i}/decision",
                          {"decision": "rejected", "note": e["note"], "decided_by": PROPOSED_BY})
        print("reject edge", e["capability"], "->", e["requires"], len(hit))
        if len(hit) != 1:
            skipped.append(f"reject {e['capability']} -> {e['requires']}: {len(hit)} active")
    for r in decisions["retire"]:
        print("retire", r["capability"], apply_qa.call(
            api, "POST", f"/graph/capabilities/{ids[r['capability']]}/decision",
            {"decision": "rejected", "decided_by": PROPOSED_BY,
             "note": (r["note"] + previous(by_code[r["capability"]]))[:2000]})["status"])
    return skipped


def main(argv):
    if argv[1] == "--rollback":
        post_rollback(argv[3].rstrip("/"), json.loads(Path(argv[2]).read_text()))
        return 0
    export = json.loads(Path(argv[1]).read_text())
    sources = json.loads(Path(argv[2]).read_text())
    tasks = json.loads(Path(argv[3]).read_text())
    tasks = tasks if isinstance(tasks, list) else tasks.get("tasks", [])
    out = Path(argv[4])
    out.mkdir(parents=True, exist_ok=True)
    g, updates, decisions, problems = demonstrated(export, sources)
    before = mapqa.run(export, tasks)
    res = mapqa.run(g, tasks)
    (out / "updates.json").write_text(json.dumps(updates, indent=1, ensure_ascii=False))
    (out / "decisions.json").write_text(json.dumps(decisions, indent=1, ensure_ascii=False))
    (out / "payload.json").write_text(json.dumps(
        {"updates": updates, "tasks": [], "decided_by": PROPOSED_BY}, ensure_ascii=False))
    (out / "demonstrated-export.json").write_text(json.dumps(g, ensure_ascii=False))
    (out / "rollback.json").write_text(json.dumps(rollback(export, updates, decisions, sources),
                                                  ensure_ascii=False))
    (out / "findings.json").write_text(json.dumps(res["findings"], indent=1, ensure_ascii=False))
    u = updates[0]
    print(json.dumps({"technologies": len(TECHNOLOGIES), "implementations": len(u["implementations"]),
                      "capabilities": len(u["capabilities"]), "new edges": len(u["dependencies"]),
                      "edges rejected": len(decisions["reject_edges"]),
                      "retired": len(decisions["retire"]), "assessments": len(u["assessments"]),
                      "before": before["summary"]["by_check"],
                      "after": res["summary"]["by_check"]}, indent=1))
    old = {(f["check"], f["record"], f["observed"]) for f in before["findings"]}
    for f in res["findings"]:
        if (f["check"], f["record"], f["observed"]) not in old:
            print(" new:", f["severity"], f["check"], f["record"], "|", f["observed"])
    if apply_qa.private_names(json.dumps(updates, ensure_ascii=False)):
        problems.append("a private place name is in the payload (country level only)")
    problems += [f"{f['check']}: {f['record']}: {f['observed']}" for f in res["findings"]
                 if f["severity"] in ("error", "warning")]
    if g.get("problems"):
        problems += [f"export problem: {p}" for p in g["problems"]]
    if problems:
        print("PROBLEMS:")
        for x in problems:
            print(" -", x)
        return 1
    if "--post" in argv:
        skipped = post(argv[argv.index("--post") + 1].rstrip("/"), export, updates, decisions)
        if skipped:
            print("SKIPPED:")
            for s in skipped:
                print(" -", s)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
