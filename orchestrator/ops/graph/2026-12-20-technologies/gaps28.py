"""Candidate technologies for the remaining 28 technical capability gaps
(re-review of publication c7ceb951, section 11 item 9; maintainer: "Do the
rest of the gaps", 2026-12-20): food and land, site, safety and handling,
materials and household. gaps19.py did the first 19. The 28 service and
organisational capabilities without a technology are not technology gaps
and are left out.

As in gaps19.py: generic technologies under their primary capability, with
sources; SUPPORTED claims repeat the passage read, INFERRED ones rest on a
source located but not read in full. Not an independent check: the
capability ranking step queues a graph review of each, and the maintenance
pass applies it. A new source whose address is already in the graph reuses
that source's key.

    gaps28.py API OUT/ [--apply] [--show]
    gaps28.py --rollback OUT/ API"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "p4", os.path.join(HERE, "..", "2026-12-17-phase4", "p4_designs.py"))
p4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p4)
call = p4.call

DAY = "2026-12-20"
BY = "maintainer (go-ahead 2026-12-20; applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), technology gaps 2026-12-20 (second set)"
WHY = ("technology research for the remaining 28 technical capability gaps (food and land, site, "
       "safety and handling, materials and household); sources located and read in summary by "
       "Claude Code, not an independent check")


def S(key, title, uri=None, family="web", source_type="web", q="medium", auth="unknown",
      lic="unknown", rev=None, bib=None):
    d = {"key": key, "family": family, "source_type": source_type, "title": title, "uri": uri,
         "source_quality": q, "source_authority": auth, "license_original": lic,
         "bibliographic": bib or {}}
    if rev:
        d["revision"] = rev
    return d


US = "US government work, public domain"
EXT = "established-reference"
NHCP = "https://www.nrcs.usda.gov/resources/guides-and-instructions/conservation-practice-standards"
SOURCES = [
    S("epa-inside-story-iaq", "US EPA and CPSC, The Inside Story: A Guide to Indoor Air Quality",
      "https://www.epa.gov/indoor-air-quality-iaq/inside-story-guide-indoor-air-quality", "us-epa",
      "web", "high", EXT, US, "EPA 402/F-08/008"),
    S("nrel-caz-depressurization-guide", "NREL Standard Work Specifications: CAZ depressurization quick "
      "guide (BPI-1200-S-2017 minimum requirements)",
      "https://sws.nrel.gov/sites/default/files/2023-11/CAZ%20Depressurization%20Quick%20Guide.pdf",
      "nrel", "technical_collection", "high", EXT, US, "2023"),
    S("energystar-clothes-washers", "ENERGY STAR: Clothes washers",
      "https://www.energystar.gov/products/clothes_washers", "energy-star", "web", "medium", EXT, US),
    S("energystar-heat-pump-dryer", "ENERGY STAR: Heat pump dryers",
      "https://www.energystar.gov/products/clothes_dryers/heat-pump-dryer", "energy-star", "web",
      "medium", EXT, US),
    S("uw-heat-damaged-forages", "University of Wisconsin Extension: Heat damaged forages: effects on "
      "forage quality", "https://fyi.extension.wisc.edu/forage/heat-damaged-forages-effects-on-forage-quality",
      "uw-extension", "web", "medium", EXT),
    S("alberta-heated-bales", "Alberta Agriculture: Heated bales: management and handling",
      "https://www1.agric.gov.ab.ca/$department/deptdocs.nsf/all/faq9923", "alberta-agriculture",
      "web", "medium", EXT),
    S("uga-b1508-baleage", "UGA Extension B1508: Baleage frequently asked questions",
      "https://fieldreport.caes.uga.edu/publications/B1508/baleage-frequently-asked-questions/",
      "uga-extension", "web", "medium", EXT),
    S("uky-agr283-baleage", "University of Kentucky AGR-283: Baleage",
      "https://publications.ca.uky.edu/sites/publications.ca.uky.edu/files/AGR283_0.pdf",
      "uky-extension", "technical_collection", "medium", EXT),
    S("usda-ah335-beekeeping-1980", "Beekeeping in the United States (USDA Agriculture Handbook 335, "
      "revised 1980)", "https://ageconsearch.umn.edu/record/322041/files/ah335rev.pdf", "usda",
      "book_manual", "high", EXT, US, "1980"),
    S("hbhc-varroa-guide", "Honey Bee Health Coalition: Tools for Varroa Management",
      "https://www.maine.gov/dacf/php/apiary/documents/HBHCVarroaManagementGuide.pdf",
      "honey-bee-health-coalition", "technical_collection", "high", EXT),
    S("fao-humane-slaughter-2001", "FAO, Guidelines for humane handling, transport and slaughter of "
      "livestock (Chambers, Grandin, Heinz and Srisuvan, 2001)",
      "https://www.fao.org/sustainable-food-value-chains/library/details/en/c/266014", "fao",
      "book_manual", "high", EXT),
    S("fsis-mobile-slaughter-guide", "USDA FSIS, Compliance Guide for Mobile Slaughter Units (2010)",
      "https://www.fsis.usda.gov/sites/default/files/media_file/2021-04/Compliance_Guide_Mobile_Slaughter.pdf",
      "usda-fsis", "technical_collection", "high", "standards-body", US, "May 2010"),
    S("fda-pmo-2023", "US FDA, Grade \"A\" Pasteurized Milk Ordinance, 2023 revision",
      "https://www.fda.gov/media/180975/download", "us-fda", "standard", "high", "standards-body", US,
      "2023"),
    S("fao-small-dairy-manual-v1", "FAO, Small-scale dairy farming manual, volume 1 (milk treatment, "
      "cheese making)", "https://www.fao.org/4/t1265e/t1265e00.htm", "fao", "book_manual", "high", EXT),
    S("fao-t0045e-yoghurt", "FAO, small-scale dairy processing: yoghurt (T0045E)",
      "https://www.fao.org/4/t0045e/t0045e04.htm", "fao", "book_manual", "medium", EXT),
    S("energypedia-grain-mill", "energypedia: Grain mill", "https://energypedia.info/wiki/Grain_Mill",
      "energypedia", "mediawiki", "medium", "practitioner", "CC BY-SA"),
    S("it-small-scale-milling-1994", "Small-scale milling: a guide for development workers "
      "(Intermediate Technology Publications, 1994)", None, "practical-action", "book_manual", "high",
      EXT, bib={"publisher": "Intermediate Technology Publications", "year": 1994}),
    S("osha-1910-272-grain-handling", "OSHA 29 CFR 1910.272: Grain handling facilities",
      "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.272", "osha", "standard",
      "high", "standards-body", US),
    S("gordon-1995-oil-extraction", "Small-scale vegetable oil extraction (Natural Resources Institute, "
      "1995)", "https://gala.gre.ac.uk/id/eprint/12074/1/12074_Gordon_Small%20scale%20vegetable%20oil%20"
      "extraction%20%28book%29%201995.pdf", "nri", "book_manual", "high", EXT, rev="1995"),
    S("fao-x5043e-oil-extraction", "FAO, small-scale oil processing: principles of extraction (X5043E)",
      "https://www.fao.org/4/x5043e/x5043E03.htm", "fao", "book_manual", "medium", EXT),
    S("attra-oilseed-processing", "ATTRA: Oilseed processing for small-scale producers",
      "https://attra.ncat.org/wp-content/uploads/2022/07/oilseed.pdf", "attra", "technical_collection",
      "medium", "practitioner"),
    S("uky-ef322-row-covers", "University of Kentucky Entomology ENTFACT-322: Row covers for insect "
      "management", "https://entomology.mgcafe.uky.edu/ef322", "uky-extension", "web", "medium", EXT),
    S("epa-ipm-introduction", "US EPA: Introduction to integrated pest management",
      "https://www.epa.gov/ipm/introduction-integrated-pest-management", "us-epa", "web", "high", EXT, US),
    S("sare-steel-in-the-field", "SARE, Steel in the Field: A Farmer's Guide to Weed Management Tools "
      "(ed. Bowman)", "https://sare.org/resources/steel-in-the-field", "sare", "book_manual", "high", EXT),
    S("wormx-famacha", "American Consortium for Small Ruminant Parasite Control: FAMACHA and targeted "
      "selective treatment", "https://www.wormx.info/famacha", "acsrpc", "web", "high", EXT),
    S("nrcs-nhcp-standards", "USDA NRCS National Handbook of Conservation Practices: conservation "
      "practice standards (codes 329, 330, 382, 412, 528, 585, 590, 606)", NHCP, "usda-nrcs",
      "standard", "high", "standards-body", US),
    S("usfs-low-volume-roads-bmp", "Keller and Sherar, Low-Volume Roads Engineering: Best Management "
      "Practices Field Guide (USDA Forest Service / USAID, 2003)",
      "https://www.fs.usda.gov/t-d/programs/forest_mgmt/projects/lowvolroads", "usda-fs", "book_manual",
      "high", EXT, "public domain", "July 2003"),
    S("access-board-ada-ch4", "US Access Board: 2010 ADA Standards, chapter 4: accessible routes "
      "(walking surfaces, ramps)", "https://www.access-board.gov/ada/chapter/ch04/", "us-access-board",
      "standard", "high", "standards-body", US),
    S("osu-electric-fence-charger", "Ohio State University Sheep Team: Considerations for selecting and "
      "installing an electric fence charger", "https://u.osu.edu/sheep/?p=5240", "osu-extension", "web",
      "medium", EXT),
    S("hse-kilns-schools", "HSE: Kilns in schools and craft studios",
      "https://www.hse.gov.uk/non-metallic-minerals/kilns-in-schools.htm", "hse", "web", "high",
      "standards-body", "Open Government Licence"),
    S("osha-1910-1053-silica", "OSHA 29 CFR 1910.1053: Respirable crystalline silica",
      "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1053", "osha", "standard",
      "high", "standards-body", US),
    S("fao-s1250e-burnt-clay-bricks", "FAO, Burnt-clay bricks (S1250E)",
      "https://www.fao.org/4/s1250e/S1250E07.htm", "fao", "book_manual", "medium", EXT),
    S("hse-indg236-portable-equipment", "HSE INDG236: Maintaining portable electric equipment in "
      "low-risk environments", "https://www.hse.gov.uk/pubns/indg236.htm", "hse", "web", "high",
      "standards-body", "Open Government Licence", "rev3 2013"),
    S("hse-indg143-manual-handling", "HSE INDG143: Manual handling at work: a brief guide",
      "https://www.hse.gov.uk/pubns/indg143.htm", "hse", "web", "high", "standards-body",
      "Open Government Licence", "rev4 2020"),
    S("hse-indg290-lifting-equipment", "HSE INDG290: Lifting equipment at work: a brief guide (LOLER)",
      "https://www.hse.gov.uk/pubns/indg290.htm", "hse", "web", "high", "standards-body",
      "Open Government Licence", "rev1 2013"),
    S("osu-front-loader-safety", "Ohio State University Extension (Ohioline): tractor front-end loader "
      "safety", "https://ohioline.osu.edu/factsheet/aex-892280", "osu-extension", "web", "medium", EXT),
    S("psu-rops", "Penn State Extension: Rollover protection for farm tractor operators",
      "https://extension.psu.edu/rollover-protection-for-farm-tractor-operators", "penn-state-extension",
      "web", "medium", EXT),
    S("niosh-2006-117-safe-lifting", "NIOSH 2006-117: Safe lifting and movement of nursing home residents",
      "https://www.cdc.gov/niosh/docs/2006-117/pdfs/2006-117.pdf", "niosh", "technical_collection",
      "high", EXT, US, "2006"),
    S("usfa-fire-extinguishers", "US Fire Administration: Fire extinguishers",
      "https://www.usfa.fema.gov/prevention/home-fires/prepare-for-fire/fire-extinguishers/", "usfa",
      "web", "high", EXT, US),
    S("usfa-home-fire-safety-brochure", "US Fire Administration: Home fire safety poster brochure (escape "
      "planning)", "https://www.usfa.fema.gov/downloads/pdf/publications/home-fire-safety-poster-brochure.pdf",
      "usfa", "web", "high", EXT, US),
    S("cdc-check-for-safety", "CDC STEADI, Check for Safety: a home fall prevention checklist for older "
      "adults", "https://www.cdc.gov/steadi/pdf/steadi_checkforsafety_brochure-print.pdf", "cdc", "web",
      "high", EXT, US),
    S("cpsc-252-childproofing", "CPSC Publication 252: Childproofing your home: 12 safety devices to "
      "protect your children", "https://www.cpsc.gov/Safety-Education/Safety-Guides/Kids-and-Babies/"
      "Childproofing-Your-Home", "cpsc", "web", "high", EXT, US, "March 2023"),
    S("basc-gutters-downspouts", "Building America Solution Center: Gutters and downspouts",
      "https://basc.pnnl.gov/resource-guides/gutters-and-downspouts", "pnnl-basc", "web", "high", EXT, US),
    S("basc-final-grade", "Building America Solution Center: Final grade slopes away from foundation",
      "https://basc.pnnl.gov/resource-guides/final-grade-slopes-away-foundation", "pnnl-basc", "web",
      "high", EXT, US),
    S("doe-window-attachments", "US DOE Energy Saver: Energy efficient window coverings",
      "https://www.energy.gov/energysaver/energy-efficient-window-attachments", "us-doe", "web", "high",
      EXT, US),
    S("basc-window-attachments", "Building America Solution Center: Window attachments: solar control and "
      "energy efficiency", "https://basc.pnnl.gov/resource-guides/window-attachments-solar-control-and-"
      "energy-efficiency", "pnnl-basc", "web", "high", EXT, US),
    S("mass-cooling-home-naturally", "Cooling your home naturally (US DOE fact sheet, Massachusetts copy)",
      "https://www.mass.gov/doc/cooling-your-home-naturally/download", "us-doe", "web", "medium", EXT, US),
    S("psu-soil-acidity-aglime", "Penn State Extension: Soil acidity and aglime",
      "https://extension.psu.edu/soil-acidity-and-aglime", "penn-state-extension", "web", "medium", EXT),
    S("msstate-soil-testing-farmer", "Mississippi State University Extension: Soil testing for the farmer",
      "https://extension.msstate.edu/publications/soil-testing-for-the-farmer", "msstate-extension",
      "web", "medium", EXT),
    S("nrcs-soil-quality-test-kit", "USDA NRCS Soil Quality Test Kit Guide (2001)", None, "usda-nrcs",
      "book_manual", "high", EXT, US, "July 2001",
      {"publisher": "USDA Agricultural Research Service and NRCS, Soil Quality Institute"}),
    S("eu-reg-178-2002-traceability", "Regulation (EC) No 178/2002, general food law (article 18: "
      "traceability)", "https://eur-lex.europa.eu/eli/reg/2002/178/oj", "eur-lex", "standard", "high",
      "standards-body"),
    S("eu-reg-1169-2011-food-information", "Regulation (EU) No 1169/2011 on the provision of food "
      "information to consumers", "https://eur-lex.europa.eu/eli/reg/2011/1169/oj", "eur-lex", "standard",
      "high", "standards-body"),
    S("eu-reg-1935-2004-food-contact", "Regulation (EC) No 1935/2004 on materials and articles intended "
      "to come into contact with food", "https://eur-lex.europa.eu/eli/reg/2004/1935/oj", "eur-lex",
      "standard", "high", "standards-body"),
    S("gutenberg-48050-needlework-economies", "Needlework Economies: A Book of Mending and Making with "
      "Oddments and Scraps (ed. Flora Klickmann), Project Gutenberg 48050",
      "https://www.gutenberg.org/ebooks/48050", "project-gutenberg", "book_manual", "medium",
      "practitioner", "public domain in the USA"),
    S("gutenberg-21534-textiles-clothing", "Textiles and Clothing (Kate Heintz Watson), Project Gutenberg "
      "21534 (chapters on patching and darning)", "https://www.gutenberg.org/ebooks/21534",
      "project-gutenberg", "book_manual", "medium", "practitioner", "public domain in the USA"),
    S("eu-dir-2008-98-waste", "Directive 2008/98/EC on waste (waste framework directive)",
      "https://eur-lex.europa.eu/eli/dir/2008/98/oj", "eur-lex", "standard", "high", "standards-body"),
]

EXISTING = {
    "WASTE_HIERARCHY": "epa-waste-hierarchy",
    "FAO_POSTHARVEST": "https://www.fao.org/4/ae075e/ae075e06.htm",
}
E = EXISTING


def A(answer, source=None, state="INFERRED", locator=""):
    return {"answer": answer, "state": state, "source": source, "locator": locator}


def T(code, cap, name, desc, pathway, boot, mat, sc, fails, ext=(), val=None, comp=None, req=None):
    return {"code": code, "kind": "technology", "capability": cap, "name": name, "description": desc,
            "pathway": pathway, "role": "candidate_implementation", "bootstrap_level": boot,
            "evidence_maturity": mat, "safety_critical": sc, "failure_modes": list(fails),
            "external_dependencies": list(ext), "validation": val or {}, "comparison": comp or {},
            "requires": req or {}, "licence_class": "unknown"}


TECHS = [
    # --- Indoor air assessment ---------------------------------------------------
    T("aq-home-walkthrough", "air-quality-assessment", "Indoor air walk-through: sources, ventilation "
      "and moisture", "A room-by-room check for the sources the EPA guide lists (combustion appliances "
      "and their venting, tobacco smoke, damp and mould, building materials and furnishings, stored "
      "chemicals, indoor work) and for ventilation that is too low to dilute them, with "
      "measurements only where a source is suspected (EPA, The Inside Story).", "practice", "B0", "E4",
      False,
      ["Sources missed because the check is done once in one season.",
       "Measurement used instead of removing or controlling an obvious source.",
       "Radon missed: it needs a long-term test, not a walk-through."],
      [], {"real_world_operation": A("The guide describes the sources of indoor pollution in the home "
                                     "and the effect of inadequate ventilation.", "epa-inside-story-iaq",
                                     "SUPPORTED")}),
    T("aq-combustion-safety-test", "air-quality-assessment", "Combustion appliance zone (CAZ) safety "
      "testing", "Open-flued boilers, water heaters and stoves tested for spillage, draft and carbon "
      "monoxide with the house set to its worst-case depressurisation (exhaust fans and dryer on, "
      "doors set), and again under natural conditions if an appliance fails (BPI-1200).", "practice",
      "B5", "E4", True,
      ["A test under normal conditions misses backdraft when exhaust fans run.",
       "Short tests misread: results need interpreting with the venting inspected.",
       "Ambient CO rising during the test: stop and return to natural conditions."],
      ["CO analyser and manometer", "trained tester"],
      {"real_world_operation": A("Minimum requirements for CAZ depressurisation testing under BPI-1200-S-2017.",
                                 "nrel-caz-depressurization-guide", "SUPPORTED")}),
    # --- Laundry -------------------------------------------------------------------
    T("laundry-washing-machine", "clo-laundry", "Automatic washing machines", "Drum washing machines "
      "that wash, rinse and spin; efficient models use about 20 % less energy and 30 % less water "
      "than standard ones (ENERGY STAR). The waste water goes to the greywater or sewer route.",
      "purchase", "B6", "E5", False,
      ["Low-temperature washes leaving biofilm and odour without a periodic hot wash.",
       "Hose bursts flooding the room.", "Detergents unsuited to a greywater reuse route."],
      ["electricity", "water supply"],
      {"measured_performance": A("Certified washers use about 20 % less energy and 30 % less water.",
                                 "energystar-clothes-washers", "SUPPORTED")}),
    T("laundry-heat-pump-dryer", "clo-laundry", "Heat-pump tumble dryers", "A closed-loop dryer that "
      "condenses the moisture from the clothes and recovers the heat, so it needs no vent and adds "
      "no moisture to the room; much less energy than a vented dryer (ENERGY STAR). Line drying "
      "outdoors or in a ventilated space is the zero-energy alternative.", "purchase", "B6", "E5",
      False,
      ["Lint filters and condensers not cleaned, so drying slows.",
       "Clothes dried indoors on racks adding moisture that causes condensation and mould."],
      ["electricity"],
      {"real_world_operation": A("Heat-pump dryers are ventless.",
                                 "energystar-heat-pump-dryer", "SUPPORTED")}),
    # --- Forage conservation (candidate capability) -------------------------------
    T("feed-field-cured-hay", "food-animal-feed", "Field-cured hay", "Forage mown at the right stage, "
      "tedded and raked to dry in the field, and baled at a moisture safe for the bale size: about "
      "20 % or less for small rectangular bales and 16-18 % for large bales, then stored dry under "
      "cover; bales checked for heating in the first weeks (Wisconsin Extension; Alberta Agriculture).",
      "practice", "B1-B5", "E5", True,
      ["Hay baled too wet heating and igniting, usually within six weeks of baling.",
       "Rain on cut forage leaching nutrients and causing mould.",
       "Mouldy hay causing farmer's lung and poisoning animals."],
      ["mower, rake and baler or hired contractor"],
      {"measured_performance": A("About 20 % moisture is the traditional storage threshold for small "
                                 "rectangular bales; 16-18 % for large bales.", "uw-heat-damaged-forages",
                                 "SUPPORTED"),
       "failures_documented": A("Hot bales and hay fires; check bale temperature after baling.",
                                "alberta-heated-bales")}),
    T("feed-baled-silage", "food-animal-feed", "Baled silage (wrapped haylage)", "Forage wilted to "
      "about 40-60 % moisture, baled and wrapped within a day in at least six layers of stretch film "
      "so it ferments without air; holes patched and bales handled without piercing the film "
      "(UGA B1508; Kentucky AGR-283).", "purchase", "B5", "E5", True,
      ["Holes in the wrap letting air in, so the bale moulds.",
       "Soil in the bale causing listeriosis or botulism.", "Plastic waste to be recycled."],
      ["baler and wrapper or contractor", "silage film"],
      {"measured_performance": A("Baleage made at 40-60 % moisture, best at 50-60 %; six layers of "
                                 "plastic for adequate oxygen exclusion.", "uga-b1508-baleage",
                                 "SUPPORTED"),
       "real_world_operation": A("Extension guidance for baleage production.", "uky-agr283-baleage")}),
    # --- Beekeeping -------------------------------------------------------------------
    T("bee-movable-frame-hive", "food-beekeeping", "Movable-frame hive beekeeping", "Colonies kept in "
      "hives with removable frames (Langstroth and similar), so brood, stores and disease can be "
      "inspected, swarms controlled by giving space or splitting, and honey extracted without "
      "destroying comb (USDA Agriculture Handbook 335).", "purchase", "B1-B4", "E5", False,
      ["Colonies starving in winter when too little honey is left.",
       "Stings and severe allergic reactions.", "Brood disease spread on shared equipment."],
      ["hives and frames", "protective clothing", "extractor"],
      {"real_world_operation": A("USDA handbook on beekeeping practice in the United States.",
                                 "usda-ah335-beekeeping-1980")}),
    T("bee-varroa-ipm", "food-beekeeping", "Varroa monitoring and integrated control", "Mite levels "
      "measured by alcohol wash or sugar roll of about 300 bees, compared with seasonal thresholds, "
      "and controlled by rotating approved treatments and non-chemical methods such as brood breaks "
      "and drone-brood removal, used as labelled (Honey Bee Health Coalition).", "practice", "B1-B4",
      "E4-E5", False,
      ["Monitoring skipped, so mites pass the threshold before treatment.",
       "Treatments used off-label, leaving residues in honey or exposing the keeper.",
       "Resistance from repeating the same miticide."],
      ["approved varroa treatments"],
      {"real_world_operation": A("Coalition guide to monitoring and control methods.", "hbhc-varroa-guide")}),
    # --- Slaughter and butchery (safety-critical) ---------------------------------
    T("butch-humane-slaughter-dressing", "food-butchery", "Humane slaughter with stunning and hygienic "
      "dressing", "Animals handled calmly, stunned effectively and bled at once, then skinned, "
      "eviscerated and split without contaminating the carcass, and chilled without a break; done "
      "by competent people where the law allows home slaughter, otherwise at an abattoir "
      "(FAO 2001 guidelines).", "practice", "B1-B4", "E5", True,
      ["Failed or delayed stunning.", "Gut contents contaminating the carcass.",
       "Carcass left warm too long.", "Slaughter waste reaching water or attracting pests."],
      ["stunning equipment", "chilling"],
      {"real_world_operation": A("FAO guidance on humane handling, transport and slaughter.",
                                 "fao-humane-slaughter-2001")}),
    T("butch-mobile-slaughter-unit", "food-butchery", "Mobile slaughter units", "A trailer or truck "
      "fitted as a small slaughter facility that comes to the farm, under the same inspection and "
      "sanitation requirements as a fixed plant, so animals are slaughtered without transport to an "
      "abattoir (FSIS compliance guide).", "other", "B5-B6", "E4", True,
      ["Inspection staff not available where the unit operates.",
       "Waste, blood and water supply not arranged at each site."],
      ["mobile slaughter service", "inspection service"],
      {"real_world_operation": A("FSIS guidance for owners of mobile slaughter units seeking inspection.",
                                 "fsis-mobile-slaughter-guide", "SUPPORTED")}),
    # --- Dairy (candidate capability) ----------------------------------------------
    T("dairy-milk-cooling", "food-dairy-processing", "Prompt milk cooling", "Milk filtered and cooled "
      "straight after milking in a bulk tank, an in-can immersion cooler or a cold water bath, and "
      "kept cold until it is processed (PMO; FAO small-scale dairy manual).", "purchase", "B2-B6",
      "E5", True,
      ["Milk left warm between milking and cooling.", "Cooler or tank not cleaned."],
      ["refrigeration or cold water"],
      {"real_world_operation": A("Cooling requirements in the milk ordinance.", "fda-pmo-2023")}),
    T("dairy-batch-pasteurisation", "food-dairy-processing", "Batch (vat) pasteurisation", "Milk heated "
      "with stirring in a vat or pan to 63 °C (145 °F) and held for 30 minutes, checked with a "
      "calibrated thermometer, then cooled quickly; the small-scale manual gives 65 °C for 30 "
      "minutes (FAO; PMO).", "practice", "B1-B5", "E5", True,
      ["Temperature not reached or not held throughout the vat.",
       "Recontamination after heating from equipment or handling.",
       "An uncalibrated thermometer."],
      ["thermometer", "heat source"],
      {"real_world_operation": A("Small-scale pasteurisation: heat to 65 °C and hold 30 minutes.",
                                 "fao-small-dairy-manual-v1", "SUPPORTED", "milk treatment unit"),
       "conventional_alternative": A("High-temperature short-time pasteurisation in a plate heat "
                                     "exchanger.", "fda-pmo-2023")}),
    T("dairy-fermented-products", "food-dairy-processing", "Yoghurt and cheese making from pasteurised "
      "milk", "Pasteurised milk cooled to 42-45 °C, inoculated with starter culture and held to set "
      "yoghurt; cheese made by souring and renneting, cutting, draining, salting and, for hard "
      "cheeses, pressing and ripening, each with its own hygiene and temperature controls (FAO).",
      "practice", "B1-B4", "E5", True,
      ["Listeria growing in soft and ripened cheeses after pasteurisation.",
       "Starter failure, so pathogens are not held back by acidity.",
       "Cheese made from raw milk without a food-process review."],
      ["starter cultures and rennet", "refrigeration"],
      {"real_world_operation": A("Process sequence: pasteurise, cool to 42-45 °C, inoculate.",
                                 "fao-t0045e-yoghurt", "SUPPORTED")}),
    # --- Grain milling (safety-critical) -----------------------------------------
    T("mill-plate-stone", "food-grain-milling", "Stone and plate (burr) mills", "Grain ground between "
      "a fixed and a turning stone or steel plate, by hand or engine; plate mills grind wet or dry "
      "products and give a coarser meal than hammer mills (energypedia; IT small-scale milling guide).",
      "purchase", "B1-B5", "E5", True,
      ["Damp or mouldy grain carrying mycotoxins into flour.",
       "Flour dust: breathing it, and fire or explosion in enclosed spaces.",
       "Entanglement at belts and shafts of powered mills."],
      ["engine or motor for powered mills"],
      {"real_world_operation": A("Plate mills grind wet and dry products; coarser than hammer mills.",
                                 "energypedia-grain-mill", "SUPPORTED"),
       "failures_documented": A("Grain dust fire and explosion hazards in grain handling.",
                                "osha-1910-272-grain-handling"),
       "built_repeatedly": A("Guide to small-scale milling equipment in development projects.",
                             "it-small-scale-milling-1994")}),
    T("mill-hammer", "food-grain-milling", "Hammer mills", "Swinging hammers on a fast rotor shatter "
      "dry grain until it passes a screen whose mesh sets the fineness; used for flour and feed "
      "(energypedia; IT small-scale milling guide).", "purchase", "B4-B5", "E5", True,
      ["Foreign objects thrown out by the rotor.", "Dust explosion in enclosed mill rooms.",
       "Noise and hearing loss."],
      ["electricity or engine"],
      {"real_world_operation": A("Hammer mills are confined to dry products; screen sets particle size.",
                                 "energypedia-grain-mill", "SUPPORTED")}),
    # --- Harvesting -----------------------------------------------------------------
    T("harv-hand-harvest-field-handling", "food-harvesting", "Hand harvesting and field handling",
      "Crops picked at the maturity their use needs with knives, clippers or by hand, into clean "
      "padded crates kept in shade, handled to avoid bruising and soil contact, and moved promptly "
      "to cooling, cleaning or storage (FAO small-scale postharvest handling practices).", "practice",
      "B0-B1", "E5", False,
      ["Harvest left in sun, so produce heats and loses storage life.",
       "Dirty containers or soil contact contaminating produce."],
      ["harvest crates"],
      {"real_world_operation": A("FAO manual of small-scale postharvest handling practices.",
                                 E["FAO_POSTHARVEST"])}),
    # --- Oil pressing (candidate capability) --------------------------------------
    T("oil-screw-expeller", "food-oil-pressing", "Screw expeller pressing", "A motor-driven screw forces "
      "cleaned, dry seed through a barrel against a choke, squeezing out oil; small expellers handle "
      "about 40 kg of seed an hour, usually cold-pressed. The oil is settled or filtered and the cake "
      "kept separate (FAO; Gordon 1995; ATTRA).", "purchase", "B4-B5", "E5", True,
      ["Moist seed giving low yields and clogging the screw; sand wearing it.",
       "Entanglement at the screw and drive.", "Rancid oil from poor clarification or storage."],
      ["electricity or engine"],
      {"measured_performance": A("Small-scale expellers about 40 kg/h.", "fao-x5043e-oil-extraction",
                                 "SUPPORTED"),
       "failures_documented": A("Moist seed leads to low yields and clogs the screw; sand wears the press.",
                                "attra-oilseed-processing", "SUPPORTED")}),
    T("oil-ram-press", "food-oil-pressing", "Manual ram press", "A hand-lever press whose piston "
      "forces seed through a cage in small strokes, designed to be worked by human power alone, for "
      "sunflower and similar seed in small batches (Gordon 1995).", "fabricate", "B2-B3", "E4", True,
      ["Hand and finger injuries at the lever and cage.", "Low extraction from hard seeds."],
      [], {"real_world_operation": A("Ram presses described among small-scale extraction methods.",
                                     "gordon-1995-oil-extraction")}),
    # --- Pests and weeds -------------------------------------------------------------
    T("pest-exclusion-netting", "food-pest-weed-management", "Insect exclusion netting and row covers",
      "Fine mesh netting or fabric row covers over crops on hoops, sealed along every edge so pests "
      "cannot get under; removed or opened at flowering for insect-pollinated crops, and checked, "
      "because pests that overwinter in the soil can emerge underneath (Kentucky ENTFACT-322).",
      "purchase", "B4-B5", "E5", False,
      ["Edges not sealed, so pests get in.", "Pollination failing under covers left on at flowering.",
       "Heat build-up under fabric in summer."],
      ["netting or row cover"],
      {"real_world_operation": A("Covers for insect management must be sealed along all edges.",
                                 "uky-ef322-row-covers", "SUPPORTED")}),
    T("pest-ipm-monitoring", "food-pest-weed-management", "Integrated pest management: monitoring and "
      "action thresholds", "Pests identified and monitored by scouting and traps, with action taken "
      "only above a threshold, prevention first, and the least risky effective control chosen; "
      "records kept and the plan updated from them (EPA).", "practice", "B0-B2", "E5", False,
      ["Pests misidentified, so the wrong control is used.",
       "Thresholds ignored, leading to unnecessary spraying.", "No records, so the plan never improves."],
      [], {"real_world_operation": A("Identify and monitor, set action thresholds, prevent, control.",
                                     "epa-ipm-introduction", "SUPPORTED")}),
    T("weed-mechanical-cultivation", "food-pest-weed-management", "Mechanical weed control",
      "Weeds controlled with hoes, tine weeders, finger and torsion weeders, rotary hoes and row "
      "cultivators, timed to small weeds, with stale seedbeds and cover crops; farmer experience "
      "with each tool is collected in SARE's Steel in the Field.", "purchase", "B1-B5", "E5", False,
      ["Cultivating too late, when weeds are too big to kill.",
       "Soil damage from cultivating wet soil."],
      ["cultivation tools"],
      {"real_world_operation": A("Guide to how each weed-control implement works, with farmers' experience.",
                                 "sare-steel-in-the-field", "SUPPORTED")}),
    # --- Goats and sheep -----------------------------------------------------------
    T("sr-famacha-targeted-treatment", "food-small-ruminants-bees", "FAMACHA scoring and targeted "
      "selective deworming", "Each animal's eyelid colour is scored against the FAMACHA chart to "
      "estimate anaemia from barber pole worm, and only animals that need it are dewormed, which slows "
      "drug resistance; needs training and an effective drug for animals that are treated "
      "(American Consortium for Small Ruminant Parasite Control).", "practice", "B0-B1", "E4", False,
      ["Scoring without training.", "Relying on FAMACHA for parasites that do not cause anaemia.",
       "No effective drug left for clinically parasitised animals."],
      ["FAMACHA card and training"],
      {"real_world_operation": A("Targeted selective treatment using FAMACHA scoring.",
                                 "wormx-famacha", "SUPPORTED")}),
    T("sr-rotational-grazing", "food-small-ruminants-bees", "Rotational (prescribed) grazing",
      "Pasture divided into paddocks grazed in turn and rested to regrow, with stocking set to the "
      "forage available, which also lowers worm burden when animals move before larvae build up "
      "(NRCS practice 528).", "practice", "B1-B3", "E4-E5", False,
      ["Overgrazing when stocking is not adjusted.", "Water not available in every paddock."],
      ["fencing", "water points"],
      {"real_world_operation": A("NRCS conservation practice standard 528 (grazing management).",
                                 "nrcs-nhcp-standards", "INFERRED", "code 528")}),
    # --- Site access -----------------------------------------------------------------
    T("access-gravel-tracks", "infra-site-access-routes", "Gravel tracks with drainage", "Tracks built "
      "on a compacted base with a gravel surface, crossfall or crown, ditches, culverts and dips to "
      "shed water, located on stable ground and maintained by grading (USFS low-volume roads field "
      "guide).", "fabricate", "B2-B5", "E5", False,
      ["Water running along the track, eroding it.", "Culverts blocked or undersized.",
       "Ruts from use in wet seasons."],
      ["gravel", "machine or contractor"],
      {"real_world_operation": A("Field guide to planning, design, construction and maintenance of "
                                 "low-volume roads.", "usfs-low-volume-roads-bmp", "SUPPORTED")}),
    T("access-accessible-paths", "infra-site-access-routes", "Accessible paths and ramps", "Paths with "
      "a firm, stable surface, enough width, a running slope no steeper than 1:20 and a cross slope "
      "no steeper than 1:48, with ramps at 1:12 at most and handrails where the rise exceeds 150 mm "
      "(2010 ADA Standards, chapter 4).", "fabricate", "B1-B5", "E5", False,
      ["Loose gravel surfaces that wheelchairs cannot cross.", "Ice and snow left on paths."],
      [], {"real_world_operation": A("ADA Standards for accessible routes, walking surfaces and ramps.",
                                     "access-board-ada-ch4")}),
    # --- Surface water --------------------------------------------------------------
    T("drain-grassed-waterways", "infra-surface-water-drainage", "Grassed waterways and swales",
      "Shaped channels with grass cover that carry runoff across land and away from buildings and "
      "tracks without eroding, to a stable outlet (NRCS practice 412).", "fabricate", "B1-B4", "E5",
      False,
      ["Gullies forming before the grass establishes.", "Waterways driven over or cultivated."],
      [], {"real_world_operation": A("NRCS conservation practice standard 412.", "nrcs-nhcp-standards",
                                     "INFERRED", "code 412")}),
    T("drain-subsurface-drains", "infra-surface-water-drainage", "Subsurface (perforated pipe) drains",
      "Perforated pipe in a gravel trench below the surface collects excess groundwater and carries "
      "it to an outlet (NRCS practice 606).", "fabricate", "B3-B5", "E5", False,
      ["Pipes silting up without a filter wrap.", "Outlet blocked or frozen."],
      [], {"real_world_operation": A("NRCS conservation practice standard 606.", "nrcs-nhcp-standards",
                                     "INFERRED", "code 606")}),
    # --- Fencing --------------------------------------------------------------------
    T("fence-post-and-wire", "infra-zoning-fencing", "Post-and-wire fencing", "Woven, barbed or plain "
      "wire on wooden or steel posts with braced corner and gate assemblies, built to the animal or "
      "boundary it controls (NRCS practice 382).", "fabricate", "B1-B5", "E5", False,
      ["Corner assemblies failing so the fence sags.", "Animals tangled in loose wire."],
      ["posts and wire"],
      {"real_world_operation": A("NRCS conservation practice standard 382.", "nrcs-nhcp-standards",
                                 "INFERRED", "code 382")}),
    T("fence-electric", "infra-zoning-fencing", "Electric fencing", "Insulated wires, tape or netting "
      "powered by a mains, battery or solar energiser with an earth system of about 1 m of earth rod "
      "per joule of output; earth-return systems control sheep and goats better (Ohio State).",
      "purchase", "B5-B6", "E5", False,
      ["Poor earthing, the most common failure.", "Vegetation shorting the fence.",
       "Animals tangled in netting."],
      ["energiser"],
      {"measured_performance": A("At least 3 feet of ground rod per joule of output.",
                                 "osu-electric-fence-charger", "SUPPORTED")}),
    # --- Ceramics (safety-critical) ----------------------------------------------
    T("cer-electric-kiln", "mat-ceramics", "Electric kilns with direct venting", "Pottery and tiles "
      "fired in an electric kiln to a controlled schedule, with a direct (downdraft) vent that draws "
      "fumes from the kiln itself and a canopy or room ventilation; clay and glaze dust controlled by "
      "wet cleaning (HSE; OSHA 1910.1053).", "purchase", "B5-B6", "E5", True,
      ["Carbon monoxide, sulphur oxides and metal fumes from unvented firings.",
       "Silica dust from dry sweeping.", "Lead in glazes or left in the kiln.", "Burns."],
      ["electricity", "vent"],
      {"real_world_operation": A("Firing gives off carbon monoxide, sulphur dioxide and metal fumes; kilns "
                                 "need ventilation.", "hse-kilns-schools", "SUPPORTED"),
       "failures_documented": A("Respirable crystalline silica exposure controls.", "osha-1910-1053-silica")}),
    T("cer-fuel-fired-kilns", "mat-ceramics", "Fuel-fired brick and pottery kilns", "Clay bricks and "
      "ware dried, then fired in clamps, intermittent kilns or continuous kilns burning wood, coal or "
      "gas, over several days for small kilns; drying longer before firing cuts fuel use "
      "(FAO burnt-clay bricks).", "fabricate", "B0-B3", "E5", True,
      ["Uneven firing leaving under- and over-fired bricks.", "Smoke and CO around kilns.",
       "Kiln collapse and burns."],
      ["fuel"],
      {"real_world_operation": A("FAO guidance on clay, drying and firing of small-scale kilns.",
                                 "fao-s1250e-burnt-clay-bricks")}),
    # --- Item recovery ---------------------------------------------------------------
    T("recov-electrical-inspection-testing", "mat-item-recovery", "Inspection and testing of recovered "
      "electrical equipment", "Recovered or repaired appliances checked before reuse: a user check, a "
      "formal visual inspection of plug, cable and casing by someone trained, and an electrical test "
      "(earth continuity, insulation) where the risk calls for it (HSE INDG236).", "practice", "B5",
      "E5", True,
      ["Damaged cables and plugs missed.", "A test result taken as proof of safety for ever.",
       "Repairs by people without the competence for the equipment."],
      ["appliance tester for formal tests"],
      {"real_world_operation": A("HSE guidance: user checks, formal visual inspection, testing where needed.",
                                 "hse-indg236-portable-equipment")}),
    # --- On-site handling -----------------------------------------------------------
    T("handling-carts-and-assessment", "mob-onsite-handling", "Wheeled handling aids and manual handling "
      "assessment", "Loads moved on wheelbarrows, sack trucks, carts and pallet trucks within their "
      "rated capacity, with lifting by hand assessed and reduced (HSE INDG143).", "purchase", "B1-B5",
      "E5", False,
      ["Back injuries from lifting that could have been avoided.", "Overloaded carts tipping."],
      [], {"real_world_operation": A("HSE guidance on assessing and reducing manual handling risk.",
                                     "hse-indg143-manual-handling")}),
    T("handling-tractor-front-loader", "mob-onsite-handling", "Tractor front loaders and pallet forks",
      "A front-end loader with bucket, forks or bale spear on a tractor with ROPS and the ballast the "
      "maker specifies, travelling with the load low; falling-object protection where loads can "
      "fall towards the driver (Ohio State; Penn State).", "purchase", "B5", "E5", True,
      ["Overturn with a raised load or without ballast.", "Round bales rolling back onto the driver.",
       "People riding in or standing under the bucket."],
      ["tractor with ROPS"],
      {"failures_documented": A("Raised loaders shift the centre of gravity; ballast and keep loads low.",
                                "osu-front-loader-safety"),
       "real_world_operation": A("ROPS with a seat belt protects the operator in an overturn.",
                                 "psu-rops")}),
    T("handling-lifting-equipment", "mob-onsite-handling", "Hoists, chain blocks and lifting accessories",
      "Loads lifted with rated hoists, chain blocks, gantries and slings, each lift planned, and the "
      "equipment thoroughly examined at set intervals (HSE INDG290, LOLER).", "purchase", "B4-B6", "E5",
      True,
      ["Lifting beyond the rated load.", "Worn slings and hooks not examined.",
       "People under suspended loads."],
      ["rated lifting equipment"],
      {"real_world_operation": A("LOLER requirements: planning, supervision, examination and inspection.",
                                 "hse-indg290-lifting-equipment")}),
    # --- Assisted transfer (candidate capability) ----------------------------------
    T("transfer-ramps", "mob-safe-handling-transfer", "Ramps for boarding and access", "Fixed or "
      "portable ramps with a slope of 1:12 or less, edge protection, landings and handrails where the "
      "rise exceeds 150 mm, so a person in a wheelchair can board or enter (2010 ADA Standards, 405).",
      "purchase", "B2-B5", "E5", True,
      ["Ramps too steep for the user or helper.", "Wet or icy ramp surfaces.",
       "Portable ramps slipping off the vehicle edge."],
      [], {"real_world_operation": A("ADA ramp requirements: slope, landings, handrails, edge protection.",
                                     "access-board-ada-ch4")}),
    T("transfer-mechanical-lifts", "mob-safe-handling-transfer", "Mechanical lifts and transfer aids",
      "Full-body and sit-to-stand lifts, transfer boards and gait belts used under a written lifting "
      "policy with trained carers, which protects carers from injury and residents from being dropped "
      "(NIOSH 2006-117).", "purchase", "B5-B6", "E5", True,
      ["Manual lifting injuring the carer.", "Slings or lifts of the wrong size or rating.",
       "Equipment refused or not used as trained."],
      ["lift equipment", "carer training"],
      {"real_world_operation": A("Programmes using mechanical lifts reduce injuries and improve care.",
                                 "niosh-2006-117-safe-lifting")}),
    # --- Fire response (candidate capability) -------------------------------------
    T("fire-extinguishers-blankets", "safety-fire-response", "Portable fire extinguishers and fire "
      "blankets", "Multipurpose (ABC) extinguishers by the kitchen, heater and workshop, and a fire "
      "blanket for cooking fires, used only on a small fire with the exit behind the user, by the "
      "PASS method: pull, aim at the base, squeeze, sweep (USFA).", "purchase", "B6", "E5", True,
      ["Water used on a cooking-oil fire.", "Extinguisher discharged, out of service or out of reach.",
       "Fighting a fire too large instead of leaving."],
      [], {"real_world_operation": A("USFA guidance on choosing and using extinguishers.",
                                     "usfa-fire-extinguishers")}),
    T("fire-escape-plan", "safety-fire-response", "Home fire escape plan and drills", "A plan with two "
      "ways out of every room, exits kept clear, windows that open, a meeting place outside, and "
      "practice at least twice a year (USFA).", "practice", "B0", "E5", True,
      ["Second exit blocked or a window frozen shut in winter.", "Plan never practised.",
       "Going back into a burning building."],
      [], {"real_world_operation": A("Know two ways out of every room; practise twice a year.",
                                     "usfa-home-fire-safety-brochure", "SUPPORTED")}),
    # --- Home hazards (safety-critical) ------------------------------------------
    T("home-fall-prevention-check", "safety-home-hazard-control", "Room-by-room fall prevention check "
      "and fixes", "A checklist walk through each room and the stairs and steps, with the fix for each "
      "hazard found: clutter removed, handrails on both sides of stairs, grab bars, lighting and "
      "non-slip surfaces (CDC Check for Safety).", "practice", "B0-B2", "E4-E5", False,
      ["Check done once and not repeated as needs change.", "Icy outdoor steps not covered."],
      [], {"real_world_operation": A("CDC checklist that finds hazards in each room and says how to fix them.",
                                     "cdc-check-for-safety", "SUPPORTED")}),
    T("home-child-safety-devices", "safety-home-hazard-control", "Child safety devices", "Safety latches "
      "and locks on cabinets with medicines and chemicals, safety gates, furniture and appliance "
      "anchors, window guards, outlet covers and smoke alarms, installed correctly and re-engaged "
      "after each use; a supplement to supervision, not a replacement (CPSC 252).", "purchase", "B5",
      "E5", True,
      ["Devices not re-engaged after use.", "Old gates with V openings that trap a child's head.",
       "Furniture and TVs not anchored."],
      [], {"real_world_operation": A("CPSC guide to twelve safety devices.", "cpsc-252-childproofing",
                                     "SUPPORTED")}),
    # --- Moisture exclusion ----------------------------------------------------------
    T("moist-gutters-downspouts", "shel-moisture-exclusion", "Gutters, downspouts and grading away "
      "from the foundation", "Roof water collected in gutters and led by downspouts at least 1.5 m "
      "(5 ft) from the foundation, or to an underground catchment at least 3 m (10 ft) away, with "
      "ground sloping away from the building (Building America Solution Center).", "fabricate",
      "B2-B5", "E5", False,
      ["Gutters blocked by leaves or ice.", "Downspouts discharging at the wall.",
       "Ground sloping towards the building."],
      [], {"real_world_operation": A("Terminate downspouts at least 5 feet from the foundation.",
                                     "basc-gutters-downspouts", "SUPPORTED")}),
    T("moist-foundation-drainage", "shel-moisture-exclusion", "Foundation drainage and capillary break",
      "A perforated perimeter drain in free-draining fill or a drainage mat at the footing, a "
      "capillary break between footing and wall and under slabs, and damp-proofing on below-grade "
      "walls, so ground water does not wet the structure (Building America Solution Center).",
      "fabricate", "B3-B5", "E5", False,
      ["Roof drains tied into the foundation drain, overloading it.",
       "Drain outlet blocked.", "No capillary break, so moisture wicks into walls."],
      [], {"real_world_operation": A("Perimeter drain, capillary break and drainage mat protect the "
                                     "foundation from saturation.", "basc-final-grade")}),
    # --- Overheating ----------------------------------------------------------------
    T("cool-external-shading", "shel-overheating-control", "External shading of windows", "Awnings, "
      "external blinds, shutters, solar screens and overhangs that stop sun before it reaches the "
      "glass; exterior shading keeps out more heat than interior shading, and retractable devices "
      "let winter sun in (DOE; Building America Solution Center).", "purchase", "B2-B5", "E5", False,
      ["Fixed shading cutting useful winter sun in a heating climate.",
       "Awnings without venting trapping hot air at the window."],
      [], {"real_world_operation": A("Exterior shades, shutters, awnings and solar screens among window "
                                     "attachments.", "doe-window-attachments", "SUPPORTED"),
           "measured_performance": A("Window attachments: cooling savings 5-25 %.", "basc-window-attachments")}),
    T("cool-night-ventilation", "shel-overheating-control", "Natural and night ventilation cooling",
      "Windows and vents opened at night when it is cooler outside, and closed with shading during "
      "the day, using cross and stack ventilation to flush heat from the building's mass "
      "(DOE fact sheet; Building America Solution Center).", "practice", "B0-B2", "E4-E5", False,
      ["Security, noise or insects keeping windows shut at night.",
       "Humid nights adding moisture."],
      [], {"real_world_operation": A("Close attachments by day, open them at night if cooler outside.",
                                     "basc-window-attachments"),
           "conventional_alternative": A("Air conditioning, which shading and natural ventilation reduce "
                                         "or avoid.", "mass-cooling-home-naturally")}),
    # --- Soil erosion and compaction ------------------------------------------------
    T("soil-reduced-tillage", "soil-erosion-compaction", "No-till and reduced tillage", "Crops "
      "established with little or no soil disturbance, leaving residue on the surface to protect the "
      "soil and keep it open (NRCS practice 329, residue and tillage management).", "practice",
      "B1-B5", "E5", False,
      ["Weed pressure rising without cultivation.", "Compaction where traffic is not controlled."],
      [], {"real_world_operation": A("NRCS conservation practice standard 329.", "nrcs-nhcp-standards",
                                     "INFERRED", "code 329")}),
    T("soil-contour-strip-cropping", "soil-erosion-compaction", "Contour farming and strip cropping",
      "Tillage and planting along the contour, and alternating strips of close-growing and row crops, "
      "to slow runoff and trap soil on slopes (NRCS practices 330 and 585).", "practice", "B1-B4", "E5",
      False,
      ["Rows off contour channelling water.", "Strips too wide for the slope."],
      [], {"real_world_operation": A("NRCS conservation practice standards 330 and 585.",
                                     "nrcs-nhcp-standards", "INFERRED", "codes 330, 585")}),
    # --- Soil nutrients and acidity -------------------------------------------------
    T("soil-liming", "soil-nutrient-acidity", "Liming to a target pH from a soil test", "Agricultural "
      "lime applied at the rate a soil test's buffer pH gives, adjusted for the lime's calcium "
      "carbonate equivalent and fineness, and worked in ahead of the crop; a one-unit pH change is a "
      "ten-fold change in acidity (Penn State).", "purchase", "B2-B5", "E5", False,
      ["Rates guessed without a test.", "Coarse lime reacting too slowly.",
       "Over-liming locking up micronutrients."],
      ["agricultural lime"],
      {"real_world_operation": A("Lime requirement from the buffer pH; lime quality as calcium carbonate equivalent.",
                                 "psu-soil-acidity-aglime", "SUPPORTED")}),
    T("soil-nutrient-management-plan", "soil-nutrient-acidity", "Nutrient management planning",
      "Nutrients from manure, compost and mineral fertilisers budgeted against crop need and soil "
      "tests, with rate, source, timing and placement chosen to limit losses to water (NRCS practice "
      "590).", "practice", "B1-B3", "E5", False,
      ["Manure nutrients not counted, so fields are over-fertilised.",
       "Spreading on frozen or saturated ground."],
      [], {"real_world_operation": A("NRCS conservation practice standard 590.", "nrcs-nhcp-standards",
                                     "INFERRED", "code 590")}),
    # --- Soil assessment -------------------------------------------------------------
    T("soil-sampling-lab-testing", "soil-zone-assessment", "Representative soil sampling and laboratory "
      "testing", "Fifteen to twenty or more cores taken at random in a zigzag over each uniform area to "
      "a fixed depth, mixed, and sent to a laboratory for pH, buffer pH, nutrients and organic matter, "
      "repeated every few years (Mississippi State Extension).", "practice", "B0-B1", "E5", False,
      ["Too few cores or mixed areas, so the sample misrepresents the field.",
       "Sampling right after lime or fertiliser."],
      ["soil testing laboratory"],
      {"real_world_operation": A("Gather at least 15 to 20 cores at random in a zigzag.",
                                 "msstate-soil-testing-farmer", "SUPPORTED")}),
    T("soil-field-test-kit", "soil-zone-assessment", "Field soil quality tests", "Infiltration, bulk "
      "density, slaking, respiration, pH and nitrate measured in the field with simple equipment, "
      "following the NRCS Soil Quality Test Kit Guide, to follow change over seasons.", "practice",
      "B1-B3", "E4", False,
      ["Single readings taken as the soil's condition.", "Tests done at different moisture each year."],
      [], {"real_world_operation": A("Test procedures and interpretation in the NRCS guide.",
                                     "nrcs-soil-quality-test-kit")}),
    # --- Packaging and traceability --------------------------------------------------
    T("pack-batch-coding-records", "store-packaging-traceability", "Batch coding, date labelling and "
      "records", "Each batch given a code and date on its label, with records of inputs, process and "
      "who received it, so goods can be traced one step back and one step forward and rotated first "
      "in, first out; labels carry the information the law requires when food is sold "
      "(Regulations 178/2002 and 1169/2011).", "practice", "B0-B2", "E5", False,
      ["No record of where a batch went, so it cannot be recalled.", "Labels missing allergens."],
      [], {"real_world_operation": A("Traceability at all stages of production, processing and distribution.",
                                     "eu-reg-178-2002-traceability", "INFERRED", "article 18"),
           "failures_documented": A("Mandatory food information, allergens included, for food supplied "
                                    "to consumers.", "eu-reg-1169-2011-food-information")}),
    T("pack-food-contact-containers", "store-packaging-traceability", "Food-contact containers and "
      "sealed packaging", "Food packed in containers made for food contact (glass, food-grade "
      "plastics, coated metal) that do not transfer their constituents to the food, sealed or "
      "vacuum-packed where the process allows, and stored at the temperature the food needs "
      "(Regulation 1935/2004).", "purchase", "B4-B6", "E5", False,
      ["Non-food containers leaching into food.",
       "Vacuum-packed low-acid food kept warm: botulism risk."],
      ["food-grade containers"],
      {"real_world_operation": A("Food-contact materials must not transfer constituents that endanger health.",
                                 "eu-reg-1935-2004-food-contact")}),
    # --- Mending ---------------------------------------------------------------------
    T("tex-hand-mending", "textile-clothing-production", "Hand mending: darning, patching and seam repair",
      "Holes darned with woven stitches, tears patched, seams resewn and buttons, hooks and zips "
      "replaced with needle and thread, as old household manuals teach (Needlework Economies; "
      "Textiles and Clothing).", "practice", "B0-B1", "E5", False,
      ["Patches of a different fibre shrinking and puckering.", "Mends left until damage spreads."],
      [], {"real_world_operation": A("Chapters on patching and darning in a household textiles manual.",
                                     "gutenberg-21534-textiles-clothing"),
           "built_repeatedly": A("A household manual of mending and making from oddments.",
                                 "gutenberg-48050-needlework-economies")}),
    # --- Waste segregation -------------------------------------------------------------
    T("waste-source-separation", "waste-solid-recovery", "Source-separated collection", "Waste and "
      "recovered material sorted where it arises into labelled containers by stream (reuse, recycling, "
      "organics, hazardous, residual), following the waste hierarchy, with unknown items held apart "
      "until assessed (EPA; Directive 2008/98/EC).", "practice", "B0-B2", "E5", False,
      ["Mixed streams contaminating recyclables.", "Hazardous items in household bins.",
       "Containers without labels."],
      ["municipal collection"],
      {"real_world_operation": A("Waste hierarchy: reduce, reuse, recycle, recover, dispose.",
                                 E["WASTE_HIERARCHY"]),
       "built_repeatedly": A("Separate collection of waste streams is required across the EU.",
                             "eu-dir-2008-98-waste", "INFERRED", "articles 10, 11, 22")}),
]


def resolve(g):
    """Map EXISTING entries given as addresses, and new sources whose address the graph
    already holds, to the graph's source keys; rewrite TECHS to use them."""
    by_uri = {}
    for s in g["sources"]:
        if s.get("uri"):
            by_uri.setdefault(s["uri"].rstrip("/"), s["key"])
    have = {s["key"] for s in g["sources"]}
    remap, problems = {}, []
    for name, ref in EXISTING.items():
        if ref.startswith("http"):
            key = by_uri.get(ref.rstrip("/"))
            if key:
                remap[ref] = key
            else:
                problems.append(f"existing source {name}: no source with address {ref}")
        elif ref not in have:
            problems.append(f"existing source missing: {ref}")
    for s in SOURCES:
        key = by_uri.get((s["uri"] or "").rstrip("/")) if s["uri"] else None
        if s["key"] not in have and key:
            remap[s["key"]] = key
    for t in TECHS:
        for a in t["validation"].values():
            if a["source"] in remap:
                a["source"] = remap[a["source"]]
    return remap, problems


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    caps = {c["code"]: c for c in g["capabilities"]}
    impls = {i["code"]: i for i in g["implementations"]}
    have = {s["key"] for s in g["sources"]}
    remap, problems = resolve(g)
    new_src = [s for s in SOURCES if s["key"] not in have and s["key"] not in remap]
    keys = have | {s["key"] for s in new_src}
    codes = [t["code"] for t in TECHS]
    for c in sorted({c for c in codes if codes.count(c) > 1}):
        problems.append(f"code twice: {c}")
    used = {a["source"] for t in TECHS for a in t["validation"].values()}
    for s in new_src:
        if s["key"] not in used:
            problems.append(f"source not used: {s['key']}")
    todo = []
    for t in TECHS:
        live = impls.get(t["code"])
        if live and live["status"] != "rejected":
            if live["kind"] == "technology" and live["capability"] == t["capability"]:
                continue  # stored by an earlier run
            problems.append(f"{t['code']} already used")
        cap = caps.get(t["capability"])
        if not cap or cap["status"] == "rejected":
            problems.append(f"{t['code']}: capability {t['capability']} not usable")
        for k, a in t["validation"].items():
            if a["source"] and a["source"] not in keys:
                problems.append(f"{t['code']} {k}: unknown source {a['source']}")
        if len(t["description"]) > 2000:
            problems.append(f"{t['code']}: description too long")
        todo.append(t)
    lines = [f"technologies {len(todo)} of {len(TECHS)} | new sources {len(new_src)} | "
             f"reused by address {remap} | capabilities {len({t['capability'] for t in TECHS})}"]
    for cap in dict.fromkeys(t["capability"] for t in TECHS):
        c = caps.get(cap, {})
        lines.append(f"{cap} [{c.get('status')}]")
        for t in TECHS:
            if t["capability"] == cap:
                sc = " SAFETY" if t["safety_critical"] else ""
                lines.append(f"    {t['code']} | {t['name']} | {t['pathway']} | {t['bootstrap_level']} | "
                             f"claimed {t['evidence_maturity']}{sc}")
    open(os.path.join(out, "plan.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines) if "--show" in argv else lines[0])
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv or not todo:
        return 0
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER, "summary": WHY,
        "sources": new_src, "implementations": todo})
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"],
          "| quarantined", r.get("quarantined"))
    after = call(api, "GET", "/graph/export?candidates=true")
    json.dump(after, open(os.path.join(out, "after.json"), "w"))
    json.dump({"update": r["update_id"], "technologies": [t["code"] for t in todo]},
              open(os.path.join(out, "done.json"), "w"), indent=1)
    stored = {i["code"] for i in after["implementations"]
              if i["kind"] == "technology" and i["status"] == "candidate"}
    print("revision", after["graph_revision"], "| problems", after["problems"],
          "| stored", len(set(codes) & stored), "of", len(codes))
    return 0 if not r["skipped"] else 3


def rollback(out, api):
    done = json.load(open(os.path.join(out, "done.json")))
    now = {i["code"]: i for i in call(api, "GET", "/graph/export?candidates=true")["implementations"]}
    n = 0
    for code in done["technologies"]:
        if code in now and now[code]["status"] != "rejected":
            call(api, "POST", f"/graph/implementations/{now[code]['id']}/decision",
                 {"decision": "rejected", "decided_by": BY + " (rollback)",
                  "note": f"rollback of technology gaps {DAY} (second set)"})
            n += 1
    print("rejected", n, "technologies; update", done["update"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
