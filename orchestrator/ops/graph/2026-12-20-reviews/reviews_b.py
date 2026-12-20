"""Technology reviews returned on 2026-12-18 and not yet applied: jobs
1870-1938 (the phase 4 maturity reviews and timber reviews, which c2_reviews.py
was to apply) and the second reviews 1990 (heat-pellet-stove, superseding
1872) and 1993 (mech-electric-motors). Applied under the rule of
c5_rereviews.py: the review's sourced maturity becomes the record's, the
hazards it lists join the failure modes, and the record is approved, except
a safety-critical record whose review recommends revise, or any whose review
recommends reject, which is corrected and left candidate for the maintainer.
A record whose capability is still a candidate is corrected and held: the API
approves no technology before its capability.

    reviews_b.py API OUT/ [--apply] [--show]
    reviews_b.py --rollback OUT/ API"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "c5", os.path.join(HERE, "..", "2026-12-17-closeout", "c5_rereviews.py"))
c5 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c5)

c5.JOBS = tuple(range(1870, 1939)) + (1990, 1993)
c5.PROPOSER = "Claude Code (claude-opus-5-5), technology reviews of 2026-12-18 applied 2026-12-20"
c5.SUMMARY = ("technology reviews returned 2026-12-18 and not applied (jobs 1870-1938, 1990, "
              "1993): sourced maturity and missing hazards")
c5.SET = {}
# Hazards as the reviews gave them, less the reviewers' notes to the maintainer; an
# empty text drops one (already on the record, or not a hazard of the technology).
c5.REWORD = {
    ("mat-pulp-moulding", "Drying is energy-intensive"):
        "Drying is slow and energy-intensive; handling and milling dried fibre makes dust, and "
        "hot moulds burn (BioResources).",
    ("mech-electric-motors", "Bearing damage from voltage spikes"):
        "Bearing damage from voltage spikes and reflected waves on inverter-driven motors: "
        "carrier frequencies above 5 kHz can damage bearings without protective measures.",
    ("mech-electric-motors", "Explosion-proof and hazardous-location"):
        "Motors in flammable atmospheres need explosion-proof construction for the hazardous "
        "location.",
    ("mech-electric-motors", "Bearing fluting"):
        "Bearing fluting (electrical discharge machining of the races) from the common-mode "
        "voltage of inverter drives.",
    ("plas-thermoplastic-recycling", "Mechanical hazards of shredding"):
        "Entanglement and drawing-in at shredders and granulators.",
    ("shel-bamboo-construction", "Reduced design life"): "",
    ("shel-light-timber-frame", "Corrosion of steel connection plates"):
        "Corrosion of steel connector plates and nails: in humid or corrosive conditions severe "
        "corrosion within 5-10 years can weaken plates and lead to collapse (OMAFRA 16-041, "
        "from farm buildings).",
    ("shel-light-timber-frame", "Historic fire-regulation height limit"): "",
    ("shel-modular-timber-panels", "Project-level business"): "",
    ("shel-straw-bale-walls", "Rodent/insect colonisation"):
        "Rodents and insects colonise bales, especially bales stored wet or enclosed damp during "
        "construction.",
    ("snow-tracked-vehicles", "Head injury without certified helmet"):
        "Head injury without a certified helmet (DOT FMVSS 218, Snell M-2010 or ECE 22.05).",
    ("snow-tracked-vehicles", "Track-system-specific hazards"):
        "Track hazards: braking and handling change on hard or paved surfaces, and a track can "
        "detach or fail.",
    ("snow-tracked-vehicles", "The tracked-conversion subcategory"): "",
    ("sodis", "Acceptance/behaviour failure mode"):
        "Low and inconsistent use: adoption averages 30-60% at the end of promotion and usually "
        "falls after it stops; people give up over the time and effort, doubts about efficacy and "
        "access to bottles (EAWAG SODIS manual 3.1.1; Emergency WASH Compendium).",
    ("store-hermetic-storage", "Grain sealed while too wet"):
        "Grain sealed while too wet goes mouldy and unsafe to eat, and seed loses germination and "
        "viability (FAO; Kumar et al. 2019).",
    ("store-ice-and-passive-cold", "Scope/definition hazard"): "",
    ("timber-forest-inventory", "Data handling"):
        "Data-handling errors: survey-software entry mistakes, lost plot provenance and "
        "double-counted re-runs.",
    ("track-gnss-tracking", "Device tampering and power loss"):
        "Trackers can be disabled, jammed or removed, and can lose power (the US FMCSA ELD rule "
        "prohibits disabling a tracking device).",
    ("track-gnss-tracking", "Privacy/consent"): "Tracking people without their consent.",
    ("trans-road-vehicle", "Operation in jurisdictions"): "",
    ("trans-road-vehicle", "Reduced protection where passive safety"):
        "Occupants not wearing seat belts: belts cut the risk of death by up to half (WHO).",
    ("trans-road-vehicle", "Winter and mud operation"):
        "Loss of traction and braking on snow, ice and spring mud, and getting stuck far from "
        "help.",
    ("water-adsorption-ion-exchange", "Centralized RO/IX"): "",
    ("water-hollow-fibre-membrane", "Membrane fouling"):
        "Membrane fouling, biofouling and flux decline set the cleaning and backwash frequency "
        "and the replacement interval (AWWA; Jacangelo et al. 1997).",
    ("water-hollow-fibre-membrane", "Disinfection pairing"):
        "Chlorine after the membrane does not cover Cryptosporidium (WHO Table 7.8: free chlorine "
        "gives 0-1 log removal), so protozoa removal rests on the membrane's pore size and "
        "integrity.",
    ("water-hollow-fibre-membrane", "Integrity-monitoring requirement"):
        "Broken fibres let pathogens through undetected without regular direct integrity testing "
        "(daily under US EPA LT2ESWTR).",
    ("water-hollow-fibre-membrane", "Product-level certification"):
        "A membrane without product-specific challenge-test and certification data (NSF/ANSI 53 "
        "type) cannot be credited with pathogen removal (US EPA LT2ESWTR).",
    ("water-insulated-cistern", "Buoyancy"):
        "Buoyancy: an empty or part-empty buried tank can float up where groundwater is high.",
    ("water-network-modelling", "Steady-state"):
        "Steady-state and extended-period simulation miss transients (water hammer, surges) "
        "unless they are modelled.",
    ("water-quality-sensing", "Electronic sensing cannot detect"):
        "Electronic probes cannot detect faecal indicator bacteria: taking probe readings as proof "
        "of microbiological safety gives false confidence.",
    ("water-quality-sensing", "Low-range sensitivity gap"):
        "Low-cost turbidity meters are not sensitive below 1 NTU (a gap WHO names).",
    ("water-reciprocating-handpump", "Bacterial contamination"):
        "Bacterial contamination when the sanitary seal, apron or drainage around the wellhead "
        "fails (WHO sanitary inspection).",
    ("ws-blacksmithing", "Thermal burns"): "Thermal burns from hot metal, the anvil and hand tools.",
    ("ws-blacksmithing", "Molten-metal splash"): "",
    ("ws-blacksmithing", "Furnace gases"):
        "Coal and coke forge gases carry sulphur dioxide and must be drawn off by an exhaust "
        "hood, not released into the room (MIT OCW 3.A04).",
    ("ws-blacksmithing", "Quench-oil fires"): "Quench-oil fires.",
    ("ws-blacksmithing", "Metal fume fever"):
        "Metal fume fever from metal-oxide fumes, such as zinc oxide from galvanised stock: "
        "prevent with exhaust ventilation and respirators.",
    ("ws-blacksmithing", "Mechanical hazards of power hammers"):
        "Impact and entanglement at power hammers and forging presses: guarding, periodic "
        "inspection and lockout during die changes (OSHA 29 CFR 1910.218).",
    ("ws-blacksmithing", "Eye and face injury"):
        "Eye and face injury from flying scale and sparks, and hearing damage from hammering and "
        "grinding.",
    ("ws-fdm-printing", "Unattended operation"):
        "Unattended heated printers are a fire risk: use thermal-runaway protection and do not "
        "leave prints unattended.",
    ("ws-replacement-boards", "Spare parts and repair information"):
        "Manufacturers may withhold spare parts and repair information, so a locally made board "
        "carries the safety burden without the maker's documentation.",
}
REPLACE_FM = {}
_configure = c5.configure


def configure(reviews, impls):
    done = _configure(reviews, impls)
    c5.c2.REPLACE_FM = {k: v for k, v in REPLACE_FM.items() if k[0] not in done}
    g = c5.call(sys.argv[1].rstrip("/"), "GET", "/graph/export?candidates=true")
    candidate = {c["code"] for c in g["capabilities"] if c["status"] == "candidate"}
    latest = {r["code"] for r in reviews
              if r.get("subject_type") == "implementation" and r.get("job_id") in c5.JOBS}
    for code in sorted(latest - set(done) - set(c5.c2.HOLD)):
        if impls[code]["capability"] in candidate:
            c5.c2.HOLD[code] = f"capability {impls[code]['capability']} is a candidate"
    return done


c5.configure = configure

if __name__ == "__main__":
    sys.exit(c5.main(sys.argv))
