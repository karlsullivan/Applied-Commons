"""Graph reviews of the workstream allocation batch (jobs 1411 and 2111-2128,
returned 2026-12-19), applied under the rule of c5_rereviews.py: the review's
sourced maturity becomes the record's, the hazards it lists join the failure
modes, and the record is approved, except a safety-critical record whose
review recommends revise, or any whose review recommends reject, which is
corrected and left candidate for the maintainer.

    reviews.py API OUT/ [--apply] [--show]
    reviews.py --rollback OUT/ API"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "c5", os.path.join(HERE, "..", "2026-12-17-closeout", "c5_rereviews.py"))
c5 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c5)

c5.JOBS = (1411,) + tuple(range(2111, 2129))
c5.PROPOSER = "Claude Code (claude-opus-5-5), technology reviews 2026-12-20"
c5.SUMMARY = ("technology reviews of the workstream allocation batch (jobs 1411, 2111-2128): "
              "sourced maturity and missing hazards")
c5.SET = {}
# Hazards as the reviews gave them, less the reviewers' notes to the maintainer; an
# empty text drops one (already on the record, or not a hazard of the technology).
c5.REWORD = {
    ("household-chlorination", "Disinfection by-products"):
        "Disinfection by-products (trihalomethanes, chlorate, bromate): long-term exposure "
        "from chlorinated water is a recognised health concern (WHO Guidelines for "
        "Drinking-water Quality, 4th ed.).",
    ("household-chlorination", "Over-dosing acute toxicity"):
        "Over-dosing: high chlorine doses cause gastrointestinal irritation; avoid skin "
        "contact with the concentrate and do not inhale its fumes (WHO).",
    ("household-chlorination", "Chemical-mixing hazard (bleach"): "",
    ("household-chlorination", "Pathogen limitation (Cryptosporidium"): "",
    ("heat-masonry-heater", "Structural floor loading"):
        "Structural floor loading: masonry heaters usually need special support to bear "
        "their weight (Wikipedia).",
    ("heat-masonry-heater", "Standard edition currency"): "",
    ("heat-masonry-heater", "US compliance caveat"): "",
    ("heat-masonry-heater", "Stale cost figure"): "",
    ("food-hydroponics", "Rockwool substrate health risk"):
        "Rockwool substrate releases irritating particles when handled, and is not "
        "biodegradable or easily recycled (MDPI review, section 2).",
    ("food-hydroponics", "Neonicotinoid seed coatings"): "",
    ("food-hydroponics", "Energy intensity per product"): "",
    ("food-hydroponics", "Peat moss substrate"): "",
    ("food-hydroponics", "Coconut fiber substrate processing"): "",
    ("food-hydroponics", "Petrochemical fertilizer dependence"): "",
    ("food-hydroponics", "Sensory and nutritional differences"): "",
    ("food-aquaponics-dwc", "Backup power / emergency aeration plan"):
        "No backup power or emergency aeration: intensive systems need both as a design "
        "requirement (FAO TP589; SRAC 451).",
    ("food-aquaponics-dwc", "Water-quality monitoring cadence"):
        "No routine water testing: the ammonia and nitrite limits (un-ionised ammonia "
        "0.05 mg/l or less; chloride:nitrite at least 10:1) protect fish only if the water "
        "is tested regularly (SRAC 451).",
    ("food-aquaponics-nft", "Low dissolved oxygen as the leading"):
        "Low dissolved oxygen, including from leaks, is the leading cause of fish deaths in "
        "aquaponic units; a full water-quality analysis is the first troubleshooting step "
        "(FAO TP589 §8.7).",
    ("food-aquaponics-nft", "Algal/filamentous growth"):
        "Filamentous algae clogging drains and channels (FAO TP589): channels need light "
        "kept out and drains cleaned.",
    ("food-aquaponics", "Pathogen entry from warm-blooded animals"):
        "Pathogen entry from warm-blooded animals: E. coli and Salmonella can enter with "
        "animal faeces (FAO TP589 ch.5.3.3).",
    ("mech-motor-pm", "Inherited motor failure modes"): "",
    ("mech-motor-pm", "Rare-earth magnet supply"): "",
    ("water-conventional-treatment", "Dissolved-contaminant coverage gap"):
        "Clarification and filtration do not remove dissolved fluoride, nitrate, arsenic, "
        "uranium, radium or mobile pesticides; source water carrying them needs other "
        "treatment.",
    ("water-conventional-treatment", "Corrosion control / lead release"):
        "Corrosion-control dosing (orthophosphate, pH adjustment) that fails or is mis-dosed "
        "raises lead and copper release from downstream plumbing.",
    ("san-vip-latrine", "Pit filling over time"):
        "Pit filling: emptying may cost a significant share of the capital cost, and the "
        "sludge needs secondary treatment or proper discharge (Compendium S.3).",
    ("san-vip-latrine", "Collapse/ safety risk"):
        "Collapse onto the digger during manual excavation of pits 3 m or deeper.",
    ("san-single-pit-latrine", "Flood overflow/failure"):
        "Flood overflow or failure: single pits are 'susceptible to failure and/or "
        "overflowing during floods' (Compendium), and a flooded pit stops treating.",
    ("san-single-pit-latrine", "Structural collapse risk scales"):
        "Collapse risk rises with pit diameter above 1.5 m and with depth in unsupported "
        "pits; pits deeper than 5 m are dangerous to dig and to empty.",
}
# Failure modes already on the records that were cut off mid-word or carry a
# reviewer's note.
REPLACE_FM = {
    ("household-chlorination", "Chlorine residual decay"):
        "Chlorine residual decay over storage time and temperature can drop the free residual "
        "below the 0.2 mg/l floor by the point of consumption; water stored for a day at high "
        "temperature may no longer be protected (Sphere 2018 p.111).",
    ("household-chlorination", "Chemical-mixing hazard:"):
        "Chemical-mixing hazard: sodium hypochlorite mixed with acidic household products "
        "(acid toilet cleaners, vinegar) releases toxic chlorine gas (ATSDR Chlorine "
        "ToxGuide); never mix bleach with acids, and dose in a ventilated place.",
    ("household-chlorination", "Pathogen limitation:"):
        "Pathogen limitation: free chlorine does not reliably inactivate Cryptosporidium "
        "oocysts and only partly inactivates Giardia (CDC EID 1999); the WHO >99.99% "
        "inactivation figure applies to enteric bacteria and viruses.",
    ("heat-masonry-heater", "Explosion:"):
        "Explosion: combustible gases can be trapped in badly built flueways and explode "
        "when the stove is re-lit (Lowimpact.org).",
    ("heat-masonry-heater", "Carbon monoxide is odorless"):
        "Carbon monoxide is odourless and colourless: the heater needs a CO alarm and the "
        "specified ventilation and clearances, not only correct damper use.",
    ("food-aquaponics-dwc", "Power or pump/aeration failure"):
        "Power or pump/aeration failure killing fish: in an intensively stocked system, "
        "aeration failure can lose the whole crop in half an hour or less (FAO TP589 §6.1.7; "
        "SRAC 451 p.5).",
    ("food-aquaponics-dwc", "Ammonia or nitrite spikes;"):
        "Ammonia or nitrite spikes: un-ionised ammonia-nitrogen in tanks should not exceed "
        "0.05 mg/l, and nitrite stops the blood carrying oxygen (FAO TP589; SRAC 451 p.4).",
    ("food-aquaponics-dwc", "Economic venture failure:"):
        "Economic venture failure: 'many commercial ventures have failed because the profits "
        "could not meet the demands of the initial investment plan' (FAO TP589 §1.6.2).",
}
_configure = c5.configure


def configure(reviews, impls):
    done = _configure(reviews, impls)
    c5.c2.REPLACE_FM = {k: v for k, v in REPLACE_FM.items() if k[0] not in done}
    return done


c5.configure = configure

if __name__ == "__main__":
    sys.exit(c5.main(sys.argv))
