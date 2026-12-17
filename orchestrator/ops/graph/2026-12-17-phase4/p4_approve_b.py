"""Second batch for p4_approve.py: graph reviews returned on 2026-12-15 after
the phase 1 run (p1_reviews.py) that recommend approve. health-medicines-access
(review 121) is held: its name starts with 'Obtain' and waits on the
maintainer's rename.

    p4_approve_b.py API OUT/ [--apply] [--show]
    p4_approve_b.py --rollback OUT/ API"""
import importlib.util
import os
import sys

spec = importlib.util.spec_from_file_location(
    "pa", os.path.join(os.path.dirname(os.path.abspath(__file__)), "p4_approve.py"))
pa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pa)

REWORD = {  # (review id, start of the reviewer's text): plain words, or None to leave out
    (116, "Thermal burns and kiln-fire"): "Burns, kiln fires and explosions, and kilns failing "
        "structurally, at firing temperature.",
    (116, "Respiratory-protection dependence"): "Dust controls (enclosure, wet grinding, "
        "ventilation) that lapse let silica exposure rise unnoticed; wear a respirator where the "
        "controls are not enough (OSHA 1910.1053).",
    (116, "Dust re-entrainment"): "Sweeping or compressed air puts settled dust back in the air: "
        "clean with wet methods or a HEPA vacuum (NIOSH).",
    (116, "Kiln cross-contamination"): "Lead-free glaze fired in a kiln once used for lead glazes "
        "can pick up lead left in the kiln (FDA).",
    (116, "Tuberculosis risk"): "Silicosis raises the risk of tuberculosis (ATSDR).",
    (116, "Lead and cadmium dust"): "Lead and cadmium dust when handling raw materials and mixing "
        "glazes, before firing as well as from finished ware.",
    (116, "Heat stress"): "Heat stress near hot kilns; noise and strain from shaping and grinding "
        "equipment.",
    (127, "Combustion hazards"): "Gas and wood-fired heaters: carbon monoxide and flue gas from a "
        "blocked or failed chimney, and chimney fire.",
    (127, "Frozen storage"): "Tanks, pipes or heat-transfer fluid freezing and bursting in cold "
        "weather or when the supply stops.",
    (127, "Thermostatic mixing valve"): "Thermostatic mixing valves can stick, scale up or fail: "
        "check them regularly (HSE HSG274 Part 2; CDC).",
    (127, "Legionella exposure route"): "Legionella infects people who breathe in spray from "
        "showers and taps: growth in the system plus a spraying outlet is the hazard.",
    (127, "Limescale and sediment"): "Scale and sediment in heaters kept below 60 °C favour "
        "Legionella and cut heat transfer: descale and flush them (OSHA).",
    (127, "Relief-valve blockage"): "A temperature and pressure relief valve can block or corrode "
        "and fail: test it, do not assume it works.",
    (130, "Carbon monoxide poisoning"): "Carbon monoxide from a wood fire or other fuel-burning "
        "heat source: it has no smell or colour and kills hundreds a year in the US. Vent "
        "fuel-burning heaters and check them every year (CDC, NFPA).",
    (130, "Chimney fire"): "Chimney fire from creosote built up by wood firing: inspect and sweep "
        "the flue (US Fire Administration).",
    (130, "Combustion-air"): "Fuel-burning appliances use up indoor oxygen; unvented ones need an "
        "oxygen-depletion sensor that shuts them off.",
    (130, "Unvented-combustion humidity"): "Unvented combustion adds water vapour, nitrogen "
        "dioxide and carbon monoxide to indoor air; air above about 70% humidity grows mould.",
    (130, "Burns / scald"): "Burns and scalds from hot store surfaces and hot fluid.",
    (130, "Freezing and failure"): "A pump, control or power failure stops distribution and can "
        "freeze the store or circuit; an off-peak electric store loses its heat in a long power "
        "cut.",
    (130, "Relief-valve / safety-device"): "Relief valves and other safety devices can stick: use "
        "listed valves and test them regularly.",
    (130, "Confined-space entry"): "Entering a large thermal store is confined-space work with "
        "limited exit (OSHA 1910.146).",
    (132, "Ammonia exposure during vault"): "Ammonia and pathogens when emptying vaults and "
        "handling urine: wear overalls, face shield, respirator, boots and gloves throughout "
        "(UNHCR/Oxfam).",
    (132, "Urine application to food crops"): "Dried faeces from the vaults used on food crops: "
        "the UNHCR/Oxfam procedure limits them to non-food crops and fruit trees.",
    (132, "Groundwater and surface-water"): "Leaking or corroded tanks and pipes let urine, high "
        "in nitrogen, potassium and salts, into ground and surface water; stored urine's high pH "
        "corrodes metal (Compendium).",
    (132, "Faecal pathogen transmission"): "Handling faeces that are not dry enough passes on "
        "pathogens: store them at least six months when ash or lime is the cover (WHO).",
    (132, "Structural failure of storage tanks"): "A storage tank can implode under vacuum when "
        "emptied by vacuum truck unless air can flow in (Compendium).",
    (133, "Containment structural collapse"): "People falling into collapsed pits or containment "
        "(WHO sanitation safety planning).",
    (133, "Toxic gas generation"): "Hydrogen sulphide and methane in contained and conveyed "
        "waste: sanitation workers killed, and explosions (WHO).",
    (133, "Vector and pest breeding"): "Flies, mosquitoes and rodents breeding in contained waste "
        "and at overflows: screen vent pipes (WHO).",
    (133, "Flood-induced overflow"): "Floods overflow pits and containment, and heavy rain "
        "overloads shared sewers, sending raw sewage into houses and waterways (WHO; US GAO).",
    (133, "Chemical contamination of separated"): "Heavy metals, pharmaceuticals and "
        "antibiotic-resistance genes in separated streams, a concern when urine goes to farmland "
        "(WHO; IWA).",
    (133, "Faecal cross-contamination"): "Faeces contaminating diverted urine during separation "
        "and collection (IWA).",
    (133, "Stormwater ingress"): "Stormwater getting into pits, and sewers too small for heavy "
        "rain, causing overflows and skin contact with wastewater (WHO).",
    (133, "Blockage and sewer degradation"): "Grease blocks sewers or catches fire; low pH "
        "degrades sewers and high pH burns workers (WHO).",
    (134, "ASHP condensate"): "Heat-pump condensate and defrost water freezing and damaging the "
        "unit in a cold snap: protect it against freezing.",
    (134, "Sizing of backup heat"): "Backup heat too small for a long outage or deep cold, when a "
        "cold-climate heat pump's defrost cycles cut its output: size the fallback for it.",
    (134, "Wood-fuel moisture"): "Wet, unseasoned firewood builds creosote and fills indoor air "
        "with fine smoke particles.",
    (135, "Power and connectivity blind"): "Power cuts and lost connections leave the monitor "
        "blind: keep a battery min/max thermometer and move stock if the temperature leaves "
        "range (Strive for 5).",
    (135, "No breach-disposition"): "A breach found with no breach procedure: stock kept or "
        "thrown away without advice. Report it and hold the stock until told what to do "
        "(Strive for 5).",
    (137, "Training decay"): "Competence fades: re-check it at intervals, and after an accident, "
        "near miss or unsafe use (OSHA).",
    (137, "Training given but never verified"): "Training given but competence never checked or "
        "supervised afterwards (HSE).",
    (137, "Self-certification"): "Users certifying their own competence with no test or "
        "observation: training alone does not show competence.",
    (137, "Competence is item- and hazard-specific"): "Competence on one item does not carry to "
        "another: restrict hazardous equipment to people trained and appointed for that item "
        "(HSE).",
    (137, "Competence of the trainer"): "The check is only as good as the checker: the trainer or "
        "checker must be qualified (OSHA).",
    (140, "Preservative-free dried"): "Food not dried far enough, or packed badly, spoils without "
        "cold storage.",
    (140, "Re-wetting during storage"): "Dried food taking up moisture in humid storage goes back "
        "above the mould threshold.",
    (140, "Mycotoxin"): "Aflatoxin and other mycotoxins formed in under-dried food stay: "
        "re-drying does not remove them.",
    (140, "Cross-contamination during handling"): "Hands, containers and surfaces contaminating "
        "food after drying, during handling and packing.",
    (142, "Container seal failure"): "Jars that fail to seal or have cracked rims: check every "
        "seal; leaking, bulging or swollen containers are signs of contamination (CDC, USDA).",
    (142, "Inadequate venting"): "A pressure canner not vented before pressurising traps air and "
        "under-processes the food (USDA).",
    (142, "Improper headspace"): "Wrong headspace and jar packing (USDA; US 21 CFR 113.83).",
    (142, "Unsafe storage conditions"): "Jars stored above 35 °C, or near stoves, hot pipes or in "
        "sun. When in doubt, throw it out; never taste to check (CDC).",
    (142, "Toxin persistence"): "Home-canned low-acid food eaten without boiling it first: "
        "boiling destroys botulinum toxin (CDC).",
    (142, "Electric multi-cooker"): "Electric multi-cookers, even with a canning button, are not "
        "safe for canning low-acid foods (CDC).",
    (142, "Borderline-pH foods"): "Tomatoes and figs can be just above pH 4.6: add lemon juice or "
        "citric acid before water-bath processing (USDA).",
    (143, "Struck by falling branches"): "Struck by falling branches or snapping trees, including "
        "barber-chair and hinge failure: most forestry deaths are struck-by (HSE).",
    (143, "Contact with overhead electric"): "Overhead power lines: keep at least two tree lengths "
        "away and contact the supply company (ILO; FISA 603).",
    (143, "Contact with moving machinery"): "Moving machinery, and chain shot from harvester "
        "saws: never cut with the saw box pointing at the cab (FISA 603).",
    (143, "Being trapped or crushed"): "Trapped or crushed by rolling logs, sliding material or "
        "collapsing stacks, especially on slopes (ILO).",
    (143, "Musculoskeletal disorders"): "Back and joint injuries from handling timber by hand, the "
        "main cause of ill health in forestry (HSE): plan work to cut lifting.",
    (143, "Wind and weather"): "Wind and weather taking control of the felling direction; slopes "
        "beyond the machine's limits (FISA 603; ILO).",
    (143, "Lone working"): "Working alone without communication or an emergency plan: agree a "
        "call-in and a way to find the site (ILO; FISA 603).",
    (143, "Haulage and road-transport"): "Struck by vehicles in haulage and loading, the largest "
        "single cause of forestry deaths (HSE).",
    (144, "Chemical contamination of the source"): "Chemicals in the source: nitrates and "
        "pesticides from farm runoff, industrial discharge, and natural arsenic or fluoride.",
    (144, "Well integrity failure"): "A cracked casing, broken sanitary seal or missing cap lets "
        "contamination into a well, however well it is sited.",
    (144, "Flood inundation"): "Floods over wells and springs, and high groundwater, need "
        "watertight construction (Sphere).",
    (144, "Backflow/cross-connection"): "Backflow from irrigation, fire or other non-drinking "
        "systems into the source.",
    (144, "Sanitary inspection"): "A passing sanitary inspection finds risk factors, not "
        "contamination: confirm with water testing.",
    (144, "Source depletion"): "Changes in the protection area (more people, new latrines, "
        "felling) not followed by a new inspection.",
    (145, "Backflow or back-siphonage"): "Backflow through unprotected connections to irrigation, "
        "sprinkler or process pipes into the supply (US EPA).",
    (145, "Loss of disinfectant residual"): "Disinfectant residual lost, letting microbes and "
        "biofilm regrow in pipes and tanks.",
    (145, "Ingress of contaminants"): "Contamination drawn in through leaks, breaks and joints "
        "when pressure drops (WHO).",
    (145, "Recontamination during household"): "Water recontaminated in household storage, "
        "handling and drawing (WHO).",
    (145, "Failure to have a documented"): "No written plan, trained people or roles for "
        "responding when something goes wrong (WHO; US EPA).",
    (145, "Sustained downtime"): "Long breakdowns from missing spares, supplies, money or skills: "
        "community systems need outside support (WEDC).",
    (147, "Eye and face injury"): "Eye and face injury from chips and sparks even with guards: "
        "wear safety glasses or a face shield.",
    (147, "Metalworking fluid mist"): "Breathing coolant mist, and skin contact with cutting "
        "fluids, cause skin and lung problems.",
    (147, "Combustible dust"): "Fine metal dust from grinding can explode in enclosed shops.",
    (147, "Crush and impact"): "Heavy chucks, workpieces and fixtures dropped or swung during "
        "setup crush hands and feet.",
    (147, "Electrical hazards"): "Electric shock from motors, drives and retrofit wiring on "
        "machine tools.",
    (150, "Evaporative coolers"): "Evaporative coolers raise humidity: unsuitable for onions, "
        "garlic and grains, or for anything that must stay below 20 °C.",
    (150, "Freezing and chilling"): "Squash and pumpkins are damaged below 10 °C; root crops and "
        "cabbage freeze below 0 °C.",
    (150, "Mold and rot"): "Mould and rot from damp, condensation or poor curing; onions need "
        "drying below 75% humidity.",
    (150, "Odor transfer"): "Garlic's smell transfers to other produce: store it apart.",
    (150, "Rot spread"): "One damaged or diseased item rots the batch: store only sound produce.",
    (150, "Rodent entry"): "Rodents getting in through unscreened vents (University of Alaska "
        "Fairbanks).",
    (150, "Condensation"): "Warm, humid air meeting cold produce condenses on it and causes decay "
        "(PNW 277).",
    (150, "Mains-voltage lethality"): "A controller wired to mains voltage can kill or start a "
        "fire if assembled wrongly.",
    (150, "Clamp sizing errors"): "A clamp too small freezes and one too large overheats and "
        "rots; ventilate it, but not too much.",
    (153, "Chronic wood-dust"): "Wood dust causes nasal cancer (IARC Group 1): control dust at "
        "saws and planers.",
    (153, "Wood-dust explosion"): "Fine wood dust in enclosures, ducts and around motors can "
        "explode (OSHA).",
    (153, "Noise-induced"): "Hearing loss from sawmill noise (HSE).",
    (153, "Struck-by and crushing"): "Struck or crushed by falling logs and timber in handling, "
        "stacking and at landings (HSE).",
    (153, "Manual-handling injuries"): "Injuries from lifting heavy logs and boards; vibration "
        "from powered saws.",
    (153, "Chainsaw use"): "Chainsaws used for felling, cross-cutting and debarking before "
        "milling can kill if used wrongly (HSE).",
    (153, "Kickback"): "Kickback at cross-cut and edging saws, and injuries freeing jammed timber "
        "without locking off (HSE HSG172).",
    (154, "Cardiac-arrest"): "No defibrillator (AED) at hand, or a delay in using it, in cardiac "
        "arrest (AHA 2025).",
    (154, "Opioid overdose"): "Opioid overdose without naloxone: current first-aid guidelines "
        "include intranasal naloxone (ANZCOR 2025; AHA 2025).",
    (154, "Mental health first aid"): None,
}

pa.APPROVE = {
    "mat-ceramics": 116, "shel-domestic-hot-water": 127, "shel-heat-storage-distribution": 130,
    "san-urine-management": 132, "san-stream-separation": 133, "space-heating-cold-climate": 134,
    "store-cold-chain-monitoring": 135, "shr-competence-check": 137, "store-drying": 140,
    "trans-asset-tracking": 141, "store-thermal-preservation": 142,
    "timber-harvest-extraction": 143, "water-source-protection": 144,
    "water-operation-maintenance": 145, "ws-machining": 147, "ws-polymer-recycling": 148,
    "store-root-cellar": 150, "timber-sawmilling": 153, "health-first-aid": 154,
}
pa.REWORD = REWORD

if __name__ == "__main__":
    sys.exit(pa.main(sys.argv))
