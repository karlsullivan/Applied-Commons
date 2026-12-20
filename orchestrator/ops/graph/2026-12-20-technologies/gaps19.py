"""Candidate technologies for the first 19 technical capability gaps
(re-review of publication c7ceb951, section 11 item 9; maintainer go-ahead
2026-12-20): workshop, timber, aquaponics processes and utilities. None of
the 19 had a technology.

Each record is a generic technology under its primary capability, with the
sources found for it. Claims marked SUPPORTED repeat what the source says in
the passage read; INFERRED claims rest on a source located but not read in
full. Nothing here is an independent check: the capability ranking step
queues a graph review of each candidate technology, and the maintenance pass
applies the review. Technologies under the five candidate capabilities wait
for those capabilities' own reviews.

    gaps19.py API OUT/ [--apply] [--show]
    gaps19.py --rollback OUT/ API"""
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
PROPOSER = "Claude Code (claude-opus-5-5), technology gaps 2026-12-20"
WHY = ("technology research for 19 capability gaps (workshop, timber, aquaponics processes, "
       "utilities); sources located and read in summary by Claude Code, not an independent check")


def S(key, title, uri=None, family="web", source_type="web", q="medium", auth="unknown",
      lic="unknown", rev=None, bib=None):
    d = {"key": key, "family": family, "source_type": source_type, "title": title, "uri": uri,
         "source_quality": q, "source_authority": auth, "license_original": lic,
         "bibliographic": bib or {}}
    if rev:
        d["revision"] = rev
    return d


US = "US government work, public domain"
SOURCES = [
    S("nasa-rp1228-fasteners-1990", "Fastener Design Manual (NASA Reference Publication 1228)",
      "https://ntrs.nasa.gov/citations/19900009424", "nasa", "book_manual", "high",
      "established-reference", US, "March 1990", {"author": "Richard T. Barrett", "report": "NASA-RP-1228"}),
    S("fpl-gtr282-ch08-fastenings", "Wood Handbook (FPL-GTR-282), chapter 8: Fastenings",
      "https://www.fpl.fs.usda.gov/documnts/fplgtr/fplgtr282/chapter_08_fpl_gtr282.pdf", "usda-fpl",
      "book_manual", "high", "established-reference", US, "2021"),
    S("fpl-gtr282-ch10-adhesives", "Wood Handbook (FPL-GTR-282), chapter 10: Wood adhesives: bond "
      "formation and performance (Frihart and Hunt)", "https://research.fs.usda.gov/treesearch/62250",
      "usda-fpl", "book_manual", "high", "established-reference", US, "2021"),
    S("fpl-gtr282-ch16-finishing", "Wood Handbook (FPL-GTR-282), chapter 16: Finishing wood", None,
      "usda-fpl", "book_manual", "high", "established-reference", US, "2021",
      {"publisher": "USDA Forest Service, Forest Products Laboratory", "report": "FPL-GTR-282"}),
    S("fpl-gtr282-ch13-drying", "Wood Handbook (FPL-GTR-282), chapter 13: Drying and control of "
      "moisture content and dimensional changes (Bergman)", None, "usda-fpl", "book_manual", "high",
      "established-reference", US, "2021", {"report": "FPL-GTR-282"}),
    S("fpl-gtr6-moisture-meters", "Electric Moisture Meters for Wood (FPL-GTR-6, W. L. James)", None,
      "usda-fpl", "book_manual", "high", "established-reference", US, None,
      {"author": "William L. James", "report": "FPL-GTR-6",
       "publisher": "USDA Forest Service, Forest Products Laboratory"}),
    S("navedtra-14250-steelworker-v1", "Steelworker, Volume 1 (NAVEDTRA 14250): ch. 1 properties and "
      "identification of metals (spark test); ch. 2 basic heat treatment",
      "https://everyspec.com/USN/NAVEDTRA/NAVEDTRA_14250_VOLUME-1_NOV1996_18385/", "us-navy",
      "book_manual", "high", "established-reference", US, "November 1996"),
    S("astm-hardness-methods", "ASTM E18 (Rockwell), E10 (Brinell) and A956 (Leeb rebound) hardness "
      "test methods", None, "astm", "standard", "high", "standards-body", "restricted"),
    S("femp-om-guide-r3-ch6", "Operations & Maintenance Best Practices: A Guide to Achieving "
      "Operational Efficiency, Release 3.0, chapter 6: Predictive maintenance technologies (US DOE FEMP, PNNL)",
      "https://www1.eere.energy.gov/femp/pdfs/OM_6.pdf", "us-doe", "book_manual", "high",
      "established-reference", US, "August 2010"),
    S("asnt-penetrant-overview", "ASNT: NDT method overview: what is liquid penetrant testing?",
      "https://www.asnt.org/standards-publications/blog/ndt-method-overview-what-is-liquid-penetrant-testing",
      "asnt", "web", "medium", "practitioner"),
    S("hse-indg317-chainsaws", "HSE INDG317: Chainsaws at work", "https://www.hse.gov.uk/pubns/indg317.htm",
      "hse", "web", "high", "standards-body", "Open Government Licence"),
    S("fao-model-code-harvesting-1996", "FAO Model Code of Forest Harvesting Practice (Dykstra and "
      "Heinrich, 1996), chapter 5: Extraction", "https://www.fao.org/4/v6530e/v6530e08.htm", "fao",
      "book_manual", "high", "established-reference"),
    S("psu-tractors-in-the-woods", "Penn State Extension: Tractors in the woods",
      "https://extension.psu.edu/tractors-in-the-woods", "penn-state-extension", "web", "medium",
      "practitioner"),
    S("ns-woodlot-m12-winching", "Nova Scotia Woodlot Management modules, module 12, lessons 3 "
      "(attachments for skidding and forwarding) and 5 (winching)",
      "https://novascotia.ca/natr/Education/woodlot/modules/module12/less5.asp", "nova-scotia-natr",
      "web", "medium", "established-reference"),
    S("epa-burnwise-best-practices", "US EPA Burn Wise: Best wood-burning practices (program record "
      "2009-2025)", "https://www.epa.gov/burnwise/best-wood-burning-practices", "us-epa", "web",
      "medium", "established-reference", US),
    S("niosh-hid8-wood-chippers", "NIOSH Hazard ID 8: Injury associated with working near or "
      "operating wood chippers (DHHS (NIOSH) 99-145)",
      "https://www.cdc.gov/niosh/docs/99-145/pdfs/99-145.pdf", "niosh", "technical_collection", "high",
      "established-reference", US, "August 1999"),
    S("fao-fp41-charcoal", "Simple technologies for charcoal making (FAO Forestry Paper 41)",
      "https://www.fao.org/4/x5328e/x5328e00.htm", "fao", "book_manual", "high",
      "established-reference", rev="1987"),
    S("cornelissen-2016-kontiki", "Cornelissen et al. (2016), Emissions and char quality of "
      "flame-curtain Kon Tiki kilns for farmer-scale charcoal/biochar production, PLoS ONE "
      "11(5): e0154617", "https://doi.org/10.1371/journal.pone.0154617", "plos-one", "other", "high",
      "peer-reviewed", "CC BY 4.0"),
    S("srac-3700-pond-aeration", "Pond Aeration (SRAC Publication 3700, Tucker, revised 2005)", None,
      "srac", "technical_collection", "high", "established-reference",
      bib={"publisher": "Southern Regional Aquaculture Center", "year": 2005}),
    S("srac-453-ras-design-2013", "Recirculating Aquaculture Tank Production Systems: A Review of "
      "Current Design Practice (SRAC Publication 453, Malone, 2013)",
      "https://www.srac.msstate.edu/pdfs/Fact%20Sheets/453%20Recirculating%20Aquaculture%20Tank%20"
      "Production%20Systems-%20A%20Review%20of%20Current%20Design%20Practice.pdf", "srac",
      "technical_collection", "high", "established-reference", rev="October 2013"),
    S("loyless-malone-1998-airlift", "Loyless and Malone (1998), Evaluation of air-lift pump "
      "capabilities for water delivery, aeration, and degasification for application to recirculating "
      "aquaculture systems, Aquacultural Engineering 18(2): 117-133",
      "https://doi.org/10.1016/S0144-8609(98)00025-9", "aquacultural-engineering", "other", "high",
      "peer-reviewed", "restricted"),
    S("davidson-summerfelt-2005-solids", "Davidson and Summerfelt (2005), Solids removal from a "
      "coldwater recirculating system: comparison of a swirl separator and a radial-flow settler, "
      "Aquacultural Engineering 33: 47-61", None, "aquacultural-engineering", "other", "high",
      "peer-reviewed", "restricted"),
    S("rusten-2006-mbbr", "Rusten, Eikebrokk, Ulgenes and Lygren (2006), Design and operations of the "
      "Kaldnes moving bed biofilm reactors, Aquacultural Engineering 34(3): 322-331", None,
      "aquacultural-engineering", "other", "high", "peer-reviewed", "restricted"),
    S("eig-protection-electric-shock", "Electrical Installation Guide (Schneider Electric), chapter F: "
      "Protection against electric shocks and electrical fires (IEC 60364 measures; TT, TN and IT systems)",
      "https://www.electrical-installation.org/enwiki/Protection_against_electric_shocks_and_electric_fires",
      "electrical-installation-guide", "mediawiki", "high", "manufacturer"),
    S("hse-hsg85-safe-working", "HSE HSG85: Electricity at work: safe working practices (3rd edition)",
      "https://www.hse.gov.uk/pubns/books/hsg85.htm", "hse", "book_manual", "high", "standards-body",
      "Open Government Licence", "2013"),
    S("osha-1910-147-lockout", "OSHA 29 CFR 1910.147: The control of hazardous energy (lockout/tagout)",
      "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.147", "osha", "standard",
      "high", "standards-body", US),
    S("doe-selecting-water-heater", "US DOE Energy Saver: Selecting a new water heater",
      "https://www.energy.gov/energysaver/selecting-new-water-heater", "us-doe", "web", "high",
      "established-reference", US),
    S("energystar-solar-water-heaters", "ENERGY STAR: Solar water heaters",
      "https://www.energystar.gov/products/solar_water_heaters", "energy-star", "web", "medium",
      "established-reference", US),
    S("doe-radiant-heating", "US DOE Energy Saver: Radiant heating",
      "https://www.energy.gov/energysaver/radiant-heating", "us-doe", "web", "high",
      "established-reference", US),
    S("doe-home-heating-2014", "US DOE Energy Saver 101: Home heating",
      "https://www.energy.gov/sites/default/files/2014/01/f6/homeHeating.pdf", "us-doe", "web", "high",
      "established-reference", US),
    S("doe-electric-resistance-heating", "US DOE Energy Saver: Electric resistance heating (includes "
      "electric thermal storage)", "https://www.energy.gov/energysaver/electric-resistance-heating",
      "us-doe", "web", "high", "established-reference", US),
    S("carbon-trust-ctg012-biomass", "Carbon Trust, Biomass heating: a practical guide for potential "
      "users (CTG012)", "https://cdn.forestresearch.gov.uk/2022/02/ct_biomass_heating_ctg012_2009.pdf",
      "carbon-trust", "book_manual", "high", "established-reference", rev="2009"),
    S("fr-bec-small-scale-heating", "Forest Research / Biomass Energy Centre: guide to small-scale "
      "(log and pellet) biomass heating", "https://cdn.forestresearch.gov.uk/2022/02/"
      "fr_bec_guide_small_scale_heating_2011.pdf", "forest-research", "book_manual", "high",
      "established-reference", rev="2011"),
    S("who-wsp-small-community-2012", "WHO, Water safety planning for small community water supplies "
      "(2012)", "https://www.who.int/publications/i/item/9789241548427", "who", "book_manual", "high",
      "standards-body"),
    S("nrcs-cps-313-waste-storage-2022", "USDA NRCS Conservation Practice Standard 313: Waste storage "
      "facility (2022)", "https://www.nrcs.usda.gov/sites/default/files/2022-12/"
      "313-NHCP-CPS-Waste-Storage-Facility-2022.pdf", "usda-nrcs", "standard", "high",
      "standards-body", US),
    S("epa-onsite-manual-2002", "US EPA, Onsite Wastewater Treatment Systems Manual (EPA/625/R-00/008)",
      "https://www.epa.gov/sites/production/files/2015-06/documents/2004_07_07_septics_septic_2002_osdm_all.pdf",
      "us-epa", "book_manual", "high", "established-reference", US, "February 2002"),
    S("en-12566-3-packaged-plants", "EN 12566-3: Small wastewater treatment systems for up to 50 PT, "
      "part 3: packaged and/or site-assembled domestic wastewater treatment plants", None, "cen",
      "standard", "high", "standards-body", "restricted"),
    S("who-2006-vol4-greywater", "WHO Guidelines for the safe use of wastewater, excreta and greywater, "
      "volume 4: Excreta and greywater use in agriculture (2006)",
      "https://www.who.int/publications/i/item/9241546859", "who", "book_manual", "high",
      "standards-body"),
    S("okstate-vermicomposting", "Oklahoma State University Extension: The basics of vermicomposting",
      "https://extension.okstate.edu/fact-sheets/the-basics-of-vermicomposting.html",
      "oklahoma-state-extension", "web", "medium", "established-reference"),
    S("uga-b1596-vermicomposting", "UGA Extension B1596: Vermicomposting basics for gardens, landscapes "
      "and farms", "https://fieldreport.caes.uga.edu/publications/B1596-01/"
      "vermicomposting-basics-for-gardens-landscapes-farms/", "uga-extension", "web", "medium",
      "established-reference"),
    S("pubmed-27499290-vermi-ecoli", "Persistence of Escherichia coli in batch and continuous "
      "vermicomposting systems (PubMed 27499290)", "https://pubmed.ncbi.nlm.nih.gov/27499290/",
      "pubmed", "other", "high", "peer-reviewed"),
    S("en-15821-sauna-stoves", "EN 15821: Multi-firing sauna stoves fired by natural wood logs: "
      "requirements and test methods", None, "cen", "standard", "high", "standards-body", "restricted"),
    S("iec-60335-2-53-sauna-heaters", "IEC 60335-2-53: Household and similar electrical appliances: "
      "particular requirements for sauna heating appliances and infrared cabins", None, "iec",
      "standard", "high", "standards-body", "restricted"),
]

# Sources already in the graph.
EXISTING = {
    "SRAC451": "srac-451-ras-overview",
    "TP589": "fao-tp589-aquaponics",
    "COMPENDIUM": "eawag-compendium-2014",
    "NEH637": "https://directives.nrcs.usda.gov/sites/default/files2/1712930717/15346.pdf",
    "AEN3": "https://directives.nrcs.usda.gov/sites/default/files2/1720031342/Agricultural%20"
            "Engineering%20210-03%2C%20%20Aeration%20of%20Ponds%20Used%20in%20Aquaculture.pdf",
    "FAO_AERATION": "https://www.fao.org/4/x5744e/x5744e0m.htm",
    "FAO_COMPOST": "https://www.fao.org/4/y5104e/y5104e04.htm",
    "HSG274": "https://www.hse.gov.uk/pubns/books/hsg274.htm",
    "OSHA_LEGIONELLA": "https://www.osha.gov/legionnaires-disease/control-prevention",
    "ILO_FORESTRY": "https://www.ilo.org/sites/default/files/2025-03/2025%20Code%20of%20practice%20"
                    "forestry%20-%20EN_1.pdf",
    "OSHA3286": "https://www.osha.gov/sites/default/files/publications/OSHA3286.pdf",
    "OSHA_WIRING": "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.305",
    "WHO_SIP": "https://www.who.int/publications/i/item/9789240089006",
    "EPA_WELLHEAD": "https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=00001PFM.TXT",
    "GDWQ_WSP": "https://www.ncbi.nlm.nih.gov/books/n/who352532/ch4",
    "CCOHS_HEAT": "https://www.ccohs.ca/oshanswers/safety_haz/metalworking/heat_treating.html",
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
    # --- Workshop: assemble, fasten and finish -------------------------------
    T("ws-threaded-fastening", "ws-hand-tools-fastening", "Threaded fastening to a controlled preload",
      "Bolts, screws and nuts chosen for material, grade, thread and coating, and tightened to a "
      "specified torque or turn so the joint holds its preload; locked against loosening where it "
      "vibrates, with washers and inserts where the parts need them. The engineer's reference covers "
      "material selection, platings, corrosion, locking methods, thread classes, fatigue and torque "
      "(NASA RP-1228).", "purchase", "B1-B5", "E5", False,
      ["A joint loosening under vibration because it was under-tightened or not locked.",
       "A fastener yielding or stripping when over-tightened, or torque read wrongly with a dry or "
       "lubricated thread the table did not assume.",
       "Galvanic corrosion between a fastener and the parts of a different metal.",
       "Fatigue failure of a bolt carrying a cyclic load with too little preload."],
      ["fasteners of known grade", "a torque wrench or a turn method"],
      {"real_world_operation": A("Standard engineering practice; the manual gives selection and torque "
                                 "guidance for design engineers.", "nasa-rp1228-fasteners-1990",
                                 "SUPPORTED", "scope"),
       "conventional_alternative": A("Riveting, welding and adhesive bonding.",
                                     "nasa-rp1228-fasteners-1990")}),
    T("ws-wood-joinery-adhesives", "ws-hand-tools-fastening", "Wood joinery, mechanical fasteners and "
      "wood adhesives", "Timber parts joined by cut joints (mortise and tenon, dovetail, lap, dowel), by "
      "nails, screws and bolts sized to the load, and by adhesives chosen for the service moisture "
      "and temperature: PVA indoors, polyurethane, resorcinol or epoxy where joints get wet. Strength "
      "of nailed, screwed and bolted joints is tabulated in Wood Handbook chapter 8; bond formation "
      "and adhesive performance in chapter 10.", "practice", "B0-B3", "E5", False,
      ["An adhesive used beyond its moisture or temperature rating, so the joint fails in service.",
       "Glue starved joints or joints glued at high wood moisture content opening as the wood dries.",
       "Nails or screws too close to an edge or end splitting the timber.",
       "Fasteners corroding in treated or wet timber."],
      ["adhesives", "fasteners"],
      {"real_world_operation": A("Covered as established practice in the Wood Handbook.",
                                 "fpl-gtr282-ch10-adhesives"),
       "conventional_alternative": A("Metal connectors and engineered timber connections.",
                                     "fpl-gtr282-ch08-fastenings")}),
    T("ws-wood-finishing", "ws-hand-tools-fastening", "Finishing wood (oils, varnishes, stains and paints)",
      "Surfaces prepared and coated to protect wood from water, sunlight and wear: penetrating oils "
      "and stains, film-forming varnishes and paints, chosen for interior or exterior exposure and "
      "renewed on a schedule (Wood Handbook chapter 16).", "practice", "B1-B5", "E5", False,
      ["Film finishes on wet wood or over end grain peeling and trapping moisture.",
       "Exterior finishes failing in sunlight without pigment or renewal.",
       "Oily rags self-heating and catching fire.",
       "Solvent vapour in a closed room; lead in old paint during stripping."],
      ["finishes and solvents"],
      {"real_world_operation": A("Established practice described in the Wood Handbook.",
                                 "fpl-gtr282-ch16-finishing")}),
    # --- Workshop: inspect and accept materials -------------------------------
    T("ws-metal-spark-identification", "ws-materials-quality", "Shop identification of unknown steel "
      "(spark, file and magnet tests)", "A scrap or unmarked piece is classed before use: a magnet "
      "separates ferrous metals; the spark stream against a grinding wheel tells low from high carbon "
      "and alloy steels and cast iron; a file shows whether it is soft or hardened; a trial piece "
      "hardened and broken confirms a tool steel. The Navy Steelworker manual gives spark stream "
      "characteristics by metal (NAVEDTRA 14250, ch. 1).", "practice", "B1-B2", "E4", False,
      ["A wrong identification putting an unknown steel into critical service.",
       "Spark reading depends on the worker's experience and a reference sample; it does not give "
       "composition.", "Grinding without eye protection or a guarded wheel."],
      [], {"real_world_operation": A("Taught as standard practice in US Navy steelworker training.",
                                     "navedtra-14250-steelworker-v1", "SUPPORTED", "ch. 1, spark test"),
           "next_level_evidence": A("Composition needs a laboratory or XRF analysis.")}),
    T("ws-hardness-testing", "ws-materials-quality", "Hardness testing (Rockwell, Brinell, rebound)",
      "Hardness measured by indentation (Rockwell, Brinell, Vickers) on a bench tester, or by rebound "
      "with a portable Leeb tester on large parts; used to accept bought material and to check heat "
      "treatment. A result is stated with the scale and test used.", "purchase", "B5-B6", "E5", False,
      ["A reading on a decarburised skin, a curved or thin part, or a rough surface misstates hardness.",
       "Converting between scales with tables outside their material range.",
       "A tester not checked against reference blocks drifting out of calibration."],
      ["hardness tester and reference blocks"],
      {"real_world_operation": A("Standardised test methods in general industrial use.",
                                 "astm-hardness-methods")}),
    T("ws-timber-moisture-metering", "ws-materials-quality", "Timber moisture metering (oven-dry and "
      "electric meters)", "Moisture content measured before timber is used or graded: by oven-drying "
      "a sample, the reference method, or with a resistance (pin) meter or a dielectric (pinless) "
      "meter corrected for species and temperature. Electric meters suit rapid sorting of lumber and "
      "checking wood in a building (FPL).", "purchase", "B5-B6", "E5", False,
      ["Readings not corrected for species or temperature.",
       "A single reading taken as the moisture of a whole stack; readings vary between pieces.",
       "Surface readings on a board still wet in the core."],
      ["moisture meter"],
      {"real_world_operation": A("Electric meters are used for rapid sorting of lumber and checking "
                                 "installed wood.", "fpl-gtr282-ch13-drying"),
       "failures_documented": A("Readings vary between pieces, so one reading may not represent a lot.",
                                "fpl-gtr6-moisture-meters")}),
    # --- Workshop: heat treatment (candidate capability) ----------------------
    T("ws-forge-heat-treatment", "ws-heat-treatment", "Forge hardening and tempering judged by colour and "
      "magnet", "Carbon tool steel heated in a forge to just above the point where it stops attracting "
      "a magnet, quenched in water, brine or oil to suit the steel, then tempered by reheating until "
      "the oxide colour for the use shows (straw for cutting edges, blue for springs). Annealing and "
      "normalising use the same fire with slow or still-air cooling (NAVEDTRA 14250, ch. 2). Suits "
      "plain carbon steels; alloy steels need measured temperatures.", "practice", "B1-B2", "E4", True,
      ["Uneven heating in the fire, so the part hardens unevenly or cracks.",
       "Colour judged in bright light, so the steel is overheated and its grain coarsened.",
       "Quench oil fires; burns from hot work; carbon monoxide from the forge indoors.",
       "Alloy or unknown steel treated by colour alone, with no test of the result."],
      ["forge fuel", "quench oil"],
      {"real_world_operation": A("Described as practice in US Navy steelworker training.",
                                 "navedtra-14250-steelworker-v1", "SUPPORTED", "ch. 2"),
       "failures_documented": A("Hazards of heat treating listed by CCOHS.", E["CCOHS_HEAT"])}),
    T("ws-furnace-heat-treatment", "ws-heat-treatment", "Electric furnace heat treatment with thermocouple "
      "control", "An electric muffle furnace or kiln with a thermocouple controller holds the hardening "
      "and tempering temperatures a steel's data sheet gives; parts are wrapped in stainless foil or "
      "coated against scale and decarburisation, quenched, and tempered in the same furnace or an "
      "oven. The result is checked by file or hardness test.", "purchase", "B4-B5", "E5", True,
      ["Thermocouple or controller error overheating the steel.",
       "Burns and quench oil fires when parts move from furnace to quench.",
       "Electrical faults in a home-built kiln.",
       "Tempering skipped or delayed, so hardened parts crack."],
      ["electric furnace", "steel data sheets"],
      {"real_world_operation": A("Standard practice for alloy and tool steels.",
                                 "navedtra-14250-steelworker-v1"),
       "failures_documented": A("Heat-treating hazards: burns, fires, fumes.", E["CCOHS_HEAT"])}),
    T("ws-case-hardening", "ws-heat-treatment", "Case hardening of low-carbon steel (pack and compound "
      "carburising)", "A low-carbon steel part given a hard, wear-resisting skin over a tough core: "
      "packed in a carbon-rich compound and held at temperature, or dipped repeatedly in carburising "
      "powder, then quenched. Suits pins, bushes and shafts made from mild steel "
      "(NAVEDTRA 14250, ch. 2).", "practice", "B1-B3", "E4", True,
      ["Case depth too shallow for the wear, or uneven.",
       "Distortion of long parts in the quench.",
       "Cyanide-based compounds and salt baths are toxic and react violently with water: not used "
       "without the controls they need."],
      ["carburising compound"],
      {"real_world_operation": A("Described in US Navy steelworker training.",
                                 "navedtra-14250-steelworker-v1")}),
    # --- Maintenance: inspect and identify defects ----------------------------
    T("mnt-vibration-monitoring", "mnt-defect-inspection", "Vibration monitoring of rotating machinery",
      "Vibration of motors, pumps, fans and gearboxes measured on a route with a portable meter or "
      "permanent sensors and trended: rising levels and characteristic frequencies show imbalance, "
      "misalignment, looseness and bearing wear before failure, so a machine is stopped by criteria "
      "rather than by breakdown (FEMP O&M guide, ch. 6).", "purchase", "B5-B6", "E4-E5", False,
      ["Readings taken at different points or loads, so trends mean nothing.",
       "Alarm limits set without a baseline for the machine.",
       "Faults that do not show in vibration, such as insulation breakdown, missed."],
      ["vibration meter or sensors"],
      {"real_world_operation": A("Listed among predictive maintenance technologies with the equipment "
                                 "each suits.", "femp-om-guide-r3-ch6", "SUPPORTED", "ch. 6 table")}),
    T("mnt-infrared-thermography", "mnt-defect-inspection", "Infrared thermography",
      "An infrared camera images surface temperature of electrical panels, connections, motors, bearings, "
      "steam traps and building envelopes under load: a hot spot compared with like components shows a "
      "loose connection, overload or failing bearing (FEMP O&M guide, ch. 6).", "purchase", "B6", "E5",
      False,
      ["Scanning panels with covers off exposes the inspector to arc flash: work to electrical safety rules.",
       "Reflective surfaces and wrong emissivity giving false temperatures.",
       "Equipment scanned unloaded, so faults do not show."],
      ["infrared camera"],
      {"real_world_operation": A("Used in substations and generator facilities, among others.",
                                 "femp-om-guide-r3-ch6", "SUPPORTED", "ch. 6, thermography")}),
    T("mnt-oil-analysis", "mnt-defect-inspection", "Lubricant oil analysis",
      "Oil samples from engines, gearboxes and hydraulics tested for wear metals, contamination, water "
      "and oil condition, by a laboratory or with simple field tests, and trended to find wear and "
      "set oil changes by condition (FEMP O&M guide, ch. 6).", "other", "B5-B6", "E4-E5", False,
      ["Samples taken from a dead leg or after an oil change misrepresent the machine.",
       "Results not trended against earlier samples."],
      ["oil analysis laboratory or test kit"],
      {"real_world_operation": A("Listed among predictive maintenance technologies.",
                                 "femp-om-guide-r3-ch6", "SUPPORTED", "ch. 6 table")}),
    T("mnt-liquid-penetrant-testing", "mnt-defect-inspection", "Liquid penetrant crack testing",
      "Surface-breaking cracks in welds, castings and shafts found by applying a coloured or "
      "fluorescent penetrant, removing the excess and applying a developer that draws penetrant out "
      "of the crack. Works only on non-porous materials; cold reduces sensitivity (ASNT).", "purchase",
      "B5", "E5", False,
      ["Poor cleaning or too short a dwell time missing cracks.",
       "Porous materials and rough surfaces giving false indications.",
       "Flammable aerosol solvents used near hot work."],
      ["penetrant kit"],
      {"real_world_operation": A("One of the oldest NDT methods: apply penetrant, remove the excess, "
                                 "apply developer.", "asnt-penetrant-overview", "SUPPORTED")}),
    # --- Timber: harvest and extract (safety-critical) ------------------------
    T("timber-motor-manual-felling", "timber-harvest-extraction", "Directional felling with a chainsaw",
      "Trees felled by a trained chainsaw operator with a planned felling direction, escape route, "
      "face cut and hinge, and back cut, then delimbed and cross-cut; felling placed to suit "
      "extraction and spare the remaining trees (HSE INDG317; FAO model code).", "practice", "B4-B5",
      "E5", True,
      ["Struck by the falling tree or branches; barber-chair and hinge failure.",
       "Chainsaw kickback and cuts without protective clothing.",
       "Working alone with no emergency plan.",
       "Hung-up trees freed by felling another tree onto them."],
      ["chainsaw", "protective clothing", "operator training"],
      {"real_world_operation": A("HSE guidance for chainsaw work, including felling.",
                                 "hse-indg317-chainsaws", "SUPPORTED"),
       "failures_documented": A("ILO code of practice on forestry safety.", E["ILO_FORESTRY"])}),
    T("timber-tractor-winch-skidding", "timber-harvest-extraction", "Skidding with a farm tractor and a "
      "three-point winch", "Logs winched to the trail and skidded by a farm tractor fitted with a "
      "PTO- or hydraulically driven forestry winch on the three-point hitch, with the tractor parked, "
      "braked and its winch shield lowered while winching; logs skidded top first or with the butt "
      "lifted. Farm tractors need a protective cab or frame and guards before entering the woods "
      "(Penn State; Nova Scotia woodlot modules).", "purchase", "B5", "E4", True,
      ["Rearward overturn when a load snags.", "Snapping winch lines and chokers.",
       "PTO shaft entanglement.", "Logs rolling or swinging into the operator."],
      ["tractor with protective cab", "forestry winch"],
      {"real_world_operation": A("Extension guidance describes three-point winches and the safety "
                                 "measures farm tractors need in the woods.", "psu-tractors-in-the-woods",
                                 "SUPPORTED"),
       "failures_documented": A("Back flips can occur when the load gets stuck.",
                                "ns-woodlot-m12-winching", "SUPPORTED", "lesson 5"),
       "conventional_alternative": A("Purpose-built skidders and forwarders.",
                                     "fao-model-code-harvesting-1996")}),
    T("timber-forwarding-trailer", "timber-harvest-extraction", "Forwarding with a timber trailer and crane",
      "Logs loaded with a hydraulic crane onto a trailer pulled by a tractor or ATV and carried clear "
      "of the ground to the roadside, which disturbs soil less than skidding (Nova Scotia woodlot "
      "modules; FAO model code).", "purchase", "B5", "E4-E5", True,
      ["Trailer overturn on side slopes.", "Crane contact with overhead lines.",
       "Logs falling from an unsecured load."],
      ["timber trailer with crane", "tractor or ATV"],
      {"real_world_operation": A("Covered in woodlot training as an extraction attachment.",
                                 "ns-woodlot-m12-winching", "INFERRED", "lesson 3")}),
    # --- Timber: residues ------------------------------------------------------
    T("timber-firewood-seasoning", "timber-residue-use", "Firewood from residues: cut, split, stacked and "
      "seasoned", "Clean offcuts, slabs and tops cut to length, split to about 15 cm (6 in) or less, "
      "stacked off the ground split side down and covered, and seasoned to 20 % moisture or less, "
      "checked on a freshly split face with a moisture meter: at least six months for softwood and a "
      "year for hardwood (EPA Burn Wise).", "practice", "B1-B4", "E4", False,
      ["Wet wood burned, giving smoke, creosote and chimney fires.",
       "Treated or painted wood burned as fuel.", "Chainsaw and log-splitter injuries."],
      [], {"measured_performance": A("Wood burns best below 20 % moisture; test the newly split face.",
                                     "epa-burnwise-best-practices", "SUPPORTED")}),
    T("timber-wood-chipping", "timber-residue-use", "Chipping residues for mulch, bedding and fuel",
      "Branches, slabs and tops fed through a disc or drum chipper to chips for mulch, animal bedding, "
      "compost feedstock or chip boilers. The most common fatal injuries are being pulled into the "
      "knives and being struck by an unlatched disc hood (NIOSH Hazard ID 8).", "purchase", "B5", "E5",
      True,
      ["Operator pulled into the feed rollers and knives.",
       "Struck by a disc hood that was unlatched or damaged.",
       "Noise and flying chips.", "Large chip piles self-heating."],
      ["chipper"],
      {"failures_documented": A("Pull-in and hood strike are the most common fatal injuries; daily "
                                "pre-start inspection of hoods and latches.", "niosh-hid8-wood-chippers",
                                "SUPPORTED")}),
    T("timber-charcoal-kilns", "timber-residue-use", "Charcoal and biochar kilns for clean wood residues",
      "Clean wood residues carbonised in earth pits and mounds, brick kilns or transportable steel "
      "and drum kilns (FAO Forestry Paper 41), or in an open flame-curtain (Kon Tiki) kiln, where the "
      "flame front at the top chars the layers below; field tests found char yields of about 22 % of "
      "dry weight and lower CO than retort and traditional kilns (Cornelissen et al. 2016). The char "
      "is fuel or, as biochar, a soil amendment.", "fabricate", "B0-B2", "E4", True,
      ["Carbon monoxide and smoke around kilns.", "Burns and kiln fires spreading to dry ground.",
       "Char not quenched fully reigniting in storage.", "Treated wood in the feed."],
      ["water for quenching"],
      {"real_world_operation": A("FAO manual gives build and operating instructions for pit, mound, "
                                 "brick and steel kilns.", "fao-fp41-charcoal", "SUPPORTED", "contents"),
       "measured_performance": A("Flame-curtain kilns: char yield 22 +/- 5 % dry weight; lower CO, "
                                 "PIC and NOx than retort and traditional kilns.",
                                 "cornelissen-2016-kontiki", "SUPPORTED", "abstract")}),
    # --- Aquaponics processes: aeration (candidate capability) -----------------
    T("proc-diffused-aeration", "proc-aeration", "Blower and diffuser aeration",
      "A low-pressure blower or air pump pushes air through pipes to diffusers or air stones in tanks "
      "and ponds; small bubbles transfer oxygen and lift water. Sized to the oxygen demand of the "
      "stock and biofilter, with a second blower or battery backup where fish depend on it (SRAC 3700; "
      "FAO aquaculture training manual, ch. 21).", "purchase", "B5", "E5", True,
      ["A power cut or blower failure stopping aeration with nothing to take over.",
       "Diffusers fouling so transfer falls.", "Undersizing for warm water, when oxygen solubility is lowest."],
      ["electricity", "blower or air pump"],
      {"real_world_operation": A("Diffused aeration is one of the standard aerator types for ponds and tanks.",
                                 E["AEN3"]),
       "conventional_alternative": A("Paddlewheels for ponds; pure oxygen for intensive systems.",
                                     "srac-3700-pond-aeration")}),
    T("proc-airlift-pumping", "proc-aeration", "Airlift pumping for circulation, aeration and degassing",
      "Air injected at the foot of a vertical pipe lifts water a short height, circulating a tank or "
      "system while adding oxygen and stripping carbon dioxide. Airlifts deliver low-head flow well but "
      "transfer gas less efficiently than open aeration, so they are designed for water delivery with "
      "the aeration counted as a supplement (Loyless and Malone 1998).", "fabricate", "B2-B5", "E3-E4",
      True,
      ["Lift height too great for the submergence, so flow collapses.",
       "Relying on the airlift for oxygen when it cannot meet demand.",
       "The blower is a single point of failure for both flow and aeration."],
      ["electricity", "blower"],
      {"measured_performance": A("Modelled 5 cm airlift, 91 cm submergence, 15 cm lift; water delivery "
                                  "exceeds gas-transfer capability at low head.",
                                  "loyless-malone-1998-airlift", "SUPPORTED", "abstract")}),
    T("proc-paddlewheel-aeration", "proc-aeration", "Paddlewheel aerators for ponds",
      "Electric or tractor-PTO paddlewheels splash surface water to add oxygen and move pond water; "
      "the most common aerator in large ponds, run continuously or as emergency aeration when "
      "dissolved oxygen falls (SRAC 3700; NRCS AEN-3).", "purchase", "B5", "E5", True,
      ["Running only after oxygen has already crashed.", "Ice and freezing in winter operation.",
       "Entanglement with rotating paddles."],
      ["electricity or tractor PTO"],
      {"real_world_operation": A("Paddlewheels are the aerator of choice for most pond aquaculture.",
                                 E["AEN3"])}),
    T("proc-co2-degassing", "proc-aeration", "Carbon dioxide degassing (stripping) columns",
      "Water falls through a packed column or cascade against a counter-flow of air, stripping the "
      "carbon dioxide fish respire, which otherwise builds up in intensive recirculating systems; "
      "degassing is one of the five functions a tank system must provide (SRAC 453).", "fabricate",
      "B2-B5", "E4", True,
      ["Column fouling so stripping falls and CO2 rises.", "Fan or pump failure."],
      ["electricity", "fan"],
      {"real_world_operation": A("Clarification, biofiltration, circulation, aeration and degassing "
                                 "are the key issues of tank systems.", "srac-453-ras-design-2013",
                                 "SUPPORTED", "introduction")}),
    # --- Aquaponics processes: biological treatment -----------------------------
    T("proc-mbbr-biofilter", "proc-biological-treatment", "Moving-bed biofilm reactor (MBBR) nitrification",
      "Plastic carriers kept moving by aeration in a tank grow nitrifying bacteria that convert ammonia "
      "to nitrate; sized by the carrier surface area needed for the ammonia load, and limited by "
      "ammonia at low concentrations and by oxygen at high ones (Rusten et al. 2006).", "purchase",
      "B4-B5", "E4-E5", False,
      ["A new filter not yet cycled, so ammonia and nitrite rise.",
       "Loss of aeration or flow killing the biofilm.", "Carriers escaping through screens."],
      ["carrier media", "blower"],
      {"real_world_operation": A("Used in freshwater and marine fish farms.", "rusten-2006-mbbr",
                                 "INFERRED", "abstract")}),
    T("proc-trickling-biofilter", "proc-biological-treatment", "Trickling (packed-media) biofilter",
      "Water sprayed over media with a large surface (plastic rings, gravel, lava rock) trickles down "
      "through air, so nitrifiers get oxygen and carbon dioxide is stripped at the same time. Used in "
      "small aquaculture and aquaponic systems and in wastewater treatment (SRAC 453; Eawag Compendium).",
      "fabricate", "B1-B4", "E4-E5", False,
      ["Uneven distribution leaving dry media.", "Clogging from solids that were not removed upstream.",
       "Freezing in unheated buildings."],
      ["pump"],
      {"real_world_operation": A("A standard treatment technology sheet.", E["COMPENDIUM"])}),
    T("proc-constructed-wetland", "proc-biological-treatment", "Subsurface-flow constructed wetland (reed bed)",
      "Settled wastewater flows horizontally or vertically through a gravel or sand bed planted with "
      "reeds; biofilms on the media and roots break down organic matter, and vertical-flow beds also "
      "nitrify. Needs pre-treatment to remove solids and land for the area the load requires "
      "(Eawag Compendium).", "fabricate", "B0-B3", "E4", False,
      ["Clogging of the bed when solids are not removed first.",
       "Reduced treatment in cold weather.", "Short-circuiting through the bed."],
      [], {"real_world_operation": A("Technology sheets for horizontal and vertical subsurface flow wetlands.",
                                     E["COMPENDIUM"])}),
    # --- Aquaponics processes: solid-liquid separation ----------------------------
    T("proc-gravity-settling", "proc-solid-liquid-separation", "Gravity settling tanks and clarifiers",
      "Water slowed in a tank (settler, radial-flow or lamella clarifier) so solids settle and are "
      "drawn off as sludge. In a trial, a radial-flow settler removed suspended solids more "
      "consistently than a swirl separator (Davidson and Summerfelt 2005; Eawag Compendium).",
      "fabricate", "B1-B3", "E5", False,
      ["Sludge left too long, so it rots and releases nutrients and gas.",
       "Overloaded settlers carrying solids over."],
      [], {"measured_performance": A("Radial-flow settler about 78 % TSS removal against about 37 % for "
                                     "a swirl separator in a coldwater system (secondary summary).",
                                     "davidson-summerfelt-2005-solids")}),
    T("proc-swirl-separator", "proc-solid-liquid-separation", "Swirl separators",
      "Water enters a cone-bottomed tank tangentially; the rotating flow carries settleable solids to "
      "a centre drain. Cheap and simple, but removes a smaller share of fine solids than settlers or "
      "screens (Davidson and Summerfelt 2005; SRAC 453).", "fabricate", "B1-B3", "E3-E4", False,
      ["Fine solids passing through to the biofilter.", "Flow rate outside the design range."],
      [], {"measured_performance": A("Lower and more variable TSS removal than a radial-flow settler.",
                                     "davidson-summerfelt-2005-solids")}),
    T("proc-screen-filtration", "proc-solid-liquid-separation", "Mechanical screen filters (drum and sieve)",
      "Rotating drum or static sieve screens of 30 to 100 micrometre mesh catch fine solids, "
      "backwashed automatically; in recirculating aquaculture a drum filter on the full flow kept "
      "solids from accumulating where settlers alone did not (SRAC 453; Davidson and Summerfelt 2005).",
      "purchase", "B5", "E4-E5", False,
      ["Screen blinding and overflow when backwash fails.", "Backwash water use and sludge disposal."],
      ["electricity", "backwash water"],
      {"real_world_operation": A("Microscreen drum filter treating the full flow was still necessary.",
                                 "davidson-summerfelt-2005-solids")}),
    # --- Utilities: protection, isolation, transfer (safety-critical) ----------
    T("elec-overcurrent-rcd-protection", "elec-protection-isolation-transfer", "Overcurrent and "
      "residual-current protection", "Fuses and circuit-breakers sized to each circuit's cable clear "
      "overloads and short circuits; residual-current devices (30 mA for additional protection) "
      "disconnect earth faults that would give a shock or start a fire. The protective measures and "
      "their use in TT, TN and IT systems follow IEC 60364 (Electrical Installation Guide, ch. F).",
      "purchase", "B6", "E5", True,
      ["Protective device rated above the cable it protects.",
       "RCD not tested, or bypassed after nuisance trips.",
       "Discrimination lost when circuits or sources are added."],
      ["qualified installer"],
      {"real_world_operation": A("IEC 60364 protective measures for all earthing systems.",
                                 "eig-protection-electric-shock", "SUPPORTED", "chapter F"),
       "conventional_alternative": A("None: required by wiring rules.")}),
    T("elec-earthing-bonding", "elec-protection-isolation-transfer", "Earthing and equipotential bonding",
      "Exposed metal parts connected to earth through a protective conductor and electrode, and "
      "extraneous metal (pipes, structures) bonded, so a fault raises no dangerous touch voltage and "
      "operates the protection; the earthing system (TT, TN or IT) sets which devices are needed "
      "(Electrical Installation Guide, ch. F).", "purchase", "B4-B6", "E5", True,
      ["A broken or corroded earth electrode or protective conductor.",
       "Lost neutral in a TN-C-S supply raising earthed parts to a dangerous voltage.",
       "A generator not earthed when it feeds a building."],
      ["qualified installer"],
      {"real_world_operation": A("Earthing systems and protection measures per IEC 60364.",
                                 "eig-protection-electric-shock", "SUPPORTED", "chapter F"),
       "failures_documented": A("A generator feeding a structure through a transfer switch must be "
                                "connected to a grounding electrode system.", E["OSHA3286"])}),
    T("elec-transfer-switching", "elec-protection-isolation-transfer", "Transfer switches and generator "
      "interlocks", "A manual or automatic transfer switch, or a mechanical interlock on the main and "
      "generator breakers, lets the installation take power from one supply at a time and never "
      "backfeeds the grid; the generator connects through an inlet, never a plug into a socket "
      "(OSHA 3286).", "purchase", "B6", "E5", True,
      ["Backfeed into the grid endangering line workers.",
       "Welded contacts paralleling two sources.", "Neutral switching errors during changeover.",
       "Generators run indoors: carbon monoxide."],
      ["qualified installer", "approved transfer equipment"],
      {"real_world_operation": A("Do not connect a generator to building wiring without a transfer switch.",
                                 E["OSHA3286"])}),
    T("elec-safe-isolation-lockout", "elec-protection-isolation-transfer", "Safe isolation: lock off, tag "
      "and prove dead", "Before work, the circuit is disconnected at a device suitable for isolation, "
      "locked off with each person's own lock and key, labelled, and proved dead at the point of work "
      "with a voltage detector checked before and after; stored energy is discharged and the work "
      "earthed where needed (HSE HSG85; OSHA 1910.147).", "practice", "B5", "E5", True,
      ["Wrong circuit isolated; no test before work.", "Another person re-energising the circuit.",
       "Stored energy in capacitors, PV strings and batteries."],
      ["locks and tags", "approved voltage detector"],
      {"real_world_operation": A("HSE guidance: make dead, secure isolation, post notices, prove dead.",
                                 "hse-hsg85-safe-working", "SUPPORTED", "contents"),
       "conventional_alternative": A("Live working, which needs justification and special precautions.",
                                     "hse-hsg85-safe-working")}),
    # --- Utilities: site distribution ------------------------------------------
    T("elec-lv-ac-wiring", "elec-site-distribution", "Low-voltage AC installation wiring from a "
      "distribution board", "Radial and ring circuits from a distribution board to loads, with cable "
      "types and cross-sections chosen for current, installation method, voltage drop and protection "
      "from damage, installed and verified by a qualified person under IEC 60364 or the national "
      "rules (Electrical Installation Guide; OSHA 1910.305).", "purchase", "B6", "E5", True,
      ["Undersized cable overheating.", "Voltage drop at long runs damaging motors.",
       "Mechanical damage to unprotected cables.", "No initial or periodic inspection and testing."],
      ["qualified installer", "cable and switchgear"],
      {"real_world_operation": A("Wiring methods regulated for general use.", E["OSHA_WIRING"])}),
    # --- Utilities: heat distribution ------------------------------------------
    T("heat-hydronic-radiators", "heat-distribution", "Pumped hydronic radiator circuits",
      "Hot water from a boiler, heat pump or store pumped through two-pipe circuits to radiators with "
      "thermostatic valves, balanced so each room gets its share; low-temperature radiators suit heat "
      "pumps (DOE).", "purchase", "B5", "E5", False,
      ["Unbalanced circuits leaving rooms cold.", "Freezing in unheated spaces when the system stops.",
       "Air and sludge blocking circulation."],
      ["circulating pump", "electricity"],
      {"real_world_operation": A("Steam and hot-water radiators are the main radiator types.",
                                 "doe-home-heating-2014")}),
    T("heat-underfloor-hydronic", "heat-distribution", "Hydronic underfloor heating",
      "Warm water at low temperature circulated through pipes in or under the floor, heating rooms by "
      "radiation; the most popular and cost-effective radiant option in heating-dominated climates, "
      "fed by gas, oil or wood boilers, solar water heaters or a mix (DOE).", "purchase", "B5", "E5",
      False,
      ["Slow response, so rooms overheat or lag.", "Leaks in buried pipes are hard to repair.",
       "Floor coverings that insulate the floor."],
      ["circulating pump", "electricity"],
      {"real_world_operation": A("Hydronic radiant systems are the most popular radiant option in "
                                 "heating-dominated climates.", "doe-radiant-heating", "SUPPORTED")}),
    T("heat-ducted-warm-air", "heat-distribution", "Ducted warm-air distribution",
      "A furnace or air-source heat pump blows heated air through ducts to rooms, with returns; leaky "
      "or uninsulated ducts outside the heated space lose much of the heat (DOE).", "purchase", "B5",
      "E5", False,
      ["Duct leakage and losses in unheated spaces.", "Unbalanced supply and return.",
       "Combustion gases entering the air stream from a cracked furnace heat exchanger."],
      ["fan", "electricity"],
      {"real_world_operation": A("Central systems generate heat in one place and distribute it.",
                                 "doe-home-heating-2014")}),
    # --- Utilities: heat storage ---------------------------------------------
    T("heat-water-accumulator", "heat-storage", "Hot-water accumulator (buffer) tank",
      "An insulated water tank charged by a log boiler, solar collectors or surplus electricity, so the "
      "boiler burns a full load at its best efficiency and the heat is drawn off later; log boilers "
      "need one (Carbon Trust CTG012; Forest Research). Vented or unvented, with temperature and "
      "pressure relief on a closed tank.", "purchase", "B4-B5", "E5", True,
      ["An undersized tank, so the boiler cycles or the demand is unmet.",
       "Overheating or overpressure without a working relief valve.",
       "Heat loss through poor insulation and pipe connections."],
      [], {"real_world_operation": A("Log boilers require a large water store (buffer, accumulator or "
                                     "thermal store) to capture the heat produced.",
                                     "fr-bec-small-scale-heating", "SUPPORTED")}),
    T("heat-electric-storage-heater", "heat-storage", "Electric thermal storage heaters",
      "Resistance elements in heat-storing ceramic bricks charge on off-peak or surplus electricity and "
      "release the heat through the day. It saves money, not energy (DOE).", "purchase", "B6", "E5",
      False,
      ["Heat used up before the evening, the time of greatest need.",
       "Charging on peak tariffs, so costs rise."],
      ["electricity, ideally off-peak or surplus"],
      {"real_world_operation": A("Most common thermal storage: resistance elements in heat-storing ceramic.",
                                 "doe-electric-resistance-heating", "SUPPORTED")}),
    # --- Utilities: domestic hot water (candidate capability) -----------------
    T("dhw-electric-storage", "shel-domestic-hot-water", "Electric storage water heater (cylinder)",
      "An insulated cylinder heated by an immersion element, stored at a temperature that controls "
      "Legionella, with temperature and pressure relief, and mixing valves at outlets where scalding is "
      "a risk (DOE; HSE HSG274).", "purchase", "B6", "E5", True,
      ["Stored water held too cool for Legionella control.",
       "A blocked or corroded relief valve on a closed cylinder.", "Scalding at outlets."],
      ["electricity"],
      {"real_world_operation": A("Conventional storage water heaters are a standard option.",
                                 "doe-selecting-water-heater"),
       "failures_documented": A("Legionella control in hot-water systems.", E["HSG274"])}),
    T("dhw-heat-pump-water-heater", "shel-domestic-hot-water", "Heat pump water heaters",
      "A heat pump moves heat from the surrounding air into a hot-water cylinder instead of generating "
      "it, using much less electricity than a resistance heater; units last about 10 to 15 years (DOE).",
      "purchase", "B6", "E5", True,
      ["Cooling and drying the room it stands in; poor performance in a cold space.",
       "Legionella if the store is kept too cool without a periodic high-temperature cycle."],
      ["electricity"],
      {"real_world_operation": A("Moves heat rather than generating it, giving high efficiency.",
                                 "doe-selecting-water-heater", "SUPPORTED")}),
    T("dhw-solar-thermal", "shel-domestic-hot-water", "Solar water heating", "Flat-plate or "
      "evacuated-tube collectors heat water or a glycol loop feeding a storage tank, with a backup "
      "heater; in freezing climates an indirect glycol or drainback system (DOE; ENERGY STAR).",
      "purchase", "B5-B6", "E5", True,
      ["Freezing and bursting in direct systems.", "Stagnation overheating the collector loop.",
       "Store held too cool by the solar input alone: Legionella."],
      ["backup heater"],
      {"real_world_operation": A("Certified systems with storage tanks and collectors.",
                                 "energystar-solar-water-heaters")}),
    # --- Utilities: water source protection (safety-critical) -------------------
    T("water-sanitary-inspection", "water-source-protection", "Sanitary inspection of the water source",
      "A yes/no inspection form for each source type (dug well, borehole, spring, rainwater, surface "
      "intake) that finds the risk factors for contamination at the source, with guidance on remedial "
      "action; confirmed by water testing (WHO sanitary inspection packages, 2024).", "practice", "B0",
      "E4-E5", True,
      ["Treating a passing inspection as proof that the water is safe.",
       "No repeat inspection after changes around the source."],
      [], {"real_world_operation": A("WHO packages for small supplies, used by health authorities and "
                                     "suppliers.", E["WHO_SIP"])}),
    T("water-wellhead-protection", "water-source-protection", "Wellhead protection: sealed casing, cap, "
      "apron and protection zone", "A drilled or dug well finished with a grouted casing, a sealed "
      "cap or cover raised above flood level, a sloped concrete apron and drainage, and kept clear of "
      "sanitation, fuel and animals within a protection zone (EPA wellhead protection; WHO sanitary "
      "inspection packages).", "fabricate", "B1-B5", "E4-E5", True,
      ["A cracked casing or missing seal letting surface water in.",
       "Floodwater over the wellhead.", "Contamination sources moving into the protection zone."],
      ["drilling contractor for boreholes"],
      {"real_world_operation": A("Wellhead protection programmes and tools.", E["EPA_WELLHEAD"])}),
    T("water-safety-planning", "water-source-protection", "Water safety planning for small supplies",
      "A step-by-step risk management plan for a small supply: assemble a team, describe the supply, "
      "identify hazards and hazardous events, plan improvements, monitor control measures and verify, "
      "then review (WHO 2012).", "practice", "B0", "E4", True,
      ["A plan written and never reviewed.", "Control measures without monitoring."],
      [], {"real_world_operation": A("WHO step-by-step guidance for small community supplies.",
                                     "who-wsp-small-community-2012", "SUPPORTED"),
           "conventional_alternative": A("End-product testing alone.", E["GDWQ_WSP"])}),
    # --- Utilities: contain and separate waste streams (safety-critical) ----------
    T("san-sealed-holding-tank", "san-stream-separation", "Sealed holding tank for blackwater",
      "A watertight tank with a high-level alarm holds toilet or all household wastewater until it is "
      "emptied by tanker to a treatment works; used where soil, groundwater or rules rule out "
      "on-site treatment (EPA onsite manual, ch. 4).", "purchase", "B5", "E4-E5", True,
      ["Overflow when emptying is missed or the alarm fails.",
       "Gases (hydrogen sulphide, methane) at the access cover.",
       "Floatation of an empty tank in high groundwater."],
      ["emptying service"],
      {"real_world_operation": A("Holding tank management is covered in the EPA manual.",
                                 "epa-onsite-manual-2002", "INFERRED", "ch. 4")}),
    T("san-manure-storage", "san-stream-separation", "Manure storage (slurry tanks and covered manure pads)",
      "Liquid manure held in tanks or lined ponds and solid manure on a covered pad with leachate "
      "collection, sized for the storage period, so it is applied when crops can use it and does not "
      "reach water (NRCS Conservation Practice Standard 313).", "fabricate", "B2-B5", "E5", True,
      ["Leaks and overflows to ground and surface water.",
       "Toxic gases released when slurry is agitated; drowning in open tanks.",
       "Storage too small for the winter period."],
      [], {"real_world_operation": A("NRCS standard for agricultural waste storage facilities.",
                                     "nrcs-cps-313-waste-storage-2022", "SUPPORTED", "scope")}),
    # --- Utilities: greywater and wastewater treatment (candidate capability) ----
    T("san-septic-tank-infiltration", "san-greywater-treatment", "Septic tank with soil infiltration",
      "A watertight tank settles and partly digests household wastewater; effluent goes to a "
      "drainfield or mound where soil completes treatment; the tank is pumped out on a schedule "
      "(EPA onsite manual; Eawag Compendium).", "fabricate", "B2-B5", "E5", True,
      ["Drainfield failure in tight or saturated soils, surfacing effluent.",
       "Too little separation from wells and groundwater.", "Tank not pumped, so solids clog the field."],
      ["emptying service"],
      {"real_world_operation": A("Siting, design, installation and maintenance covered by the EPA manual.",
                                 "epa-onsite-manual-2002", "SUPPORTED"),
       "failures_documented": A("Septic tank and leach field technology sheets.", E["COMPENDIUM"])}),
    T("san-packaged-treatment-plant", "san-greywater-treatment", "Packaged small wastewater treatment plant",
      "A factory-made aerobic unit (activated sludge, SBR or biofilm) treating household wastewater "
      "to a tested discharge quality, tested to EN 12566-3; needs power and regular servicing "
      "(EPA onsite manual).", "purchase", "B6", "E4-E5", True,
      ["Treatment lost when the blower stops or servicing lapses.",
       "Sludge build-up and carry-over.", "Shock loads and cleaning chemicals upsetting the biology."],
      ["electricity", "servicing", "sludge emptying"],
      {"real_world_operation": A("Products tested to the European standard for packaged plants.",
                                 "en-12566-3-packaged-plants")}),
    T("san-greywater-mulch-basins", "san-greywater-treatment", "Greywater diverted to mulch basins",
      "Laundry and shower water, without toilet waste, piped by gravity to subsurface outlets in "
      "mulched basins around trees and shrubs, never to food eaten raw, with a diversion valve to the "
      "sewer or septic system (WHO 2006, vol. 4).", "fabricate", "B1-B3", "E3-E4", True,
      ["Pathogens from nappies and washing reaching people or produce.",
       "Basins freezing or flooding in winter.", "Salts and detergents building up in soil.",
       "Cross-connection with drinking water."],
      [], {"real_world_operation": A("WHO guidelines assess and manage the microbial risks of greywater use.",
                                     "who-2006-vol4-greywater")}),
    # --- Utilities: organic residues (candidate capability) --------------------
    T("mat-hot-composting", "mat-organic-processing", "Hot composting (windrow, static pile, bin)",
      "A mix of carbon-rich and nitrogen-rich residues at a C:N of about 25-40:1 and 40-60 % moisture, "
      "built into windrows, aerated static piles or insulated bins, held hot long enough to kill "
      "pathogens and weed seeds, then cured (NRCS National Engineering Handbook 637 ch. 2; FAO).",
      "practice", "B0-B3", "E4-E5", True,
      ["Pile too cool or too short to sanitise.", "Runoff and leachate reaching water.",
       "Spontaneous combustion of large piles.", "Bioaerosols when turning."],
      [], {"real_world_operation": A("NRCS engineering chapter on composting methods and mixture design.",
                                     E["NEH637"]),
           "conventional_alternative": A("Anaerobic digestion (san-anaerobic-digestion).")}),
    T("mat-vermicomposting", "mat-organic-processing", "Vermicomposting", "Composting worms (most "
      "commonly Eisenia fetida) convert kitchen and garden waste in bins or beds kept cool and moist. "
      "It never reaches the heat that kills pathogens and weed seeds, so manure goes through a hot "
      "stage first and vermicompost is not assumed pathogen-free (Oklahoma State and UGA Extension; "
      "PubMed 27499290).", "practice", "B0-B1", "E4", True,
      ["Pathogens surviving in vermicompost used on food crops.",
       "Worms killed by heat, freezing or salty feed.", "Leachate from undigested material."],
      [], {"failures_documented": A("Worm bins do not reach temperatures that neutralise pathogens.",
                                    "uga-b1596-vermicomposting", "SUPPORTED"),
           "measured_performance": A("Vermicomposting lacks the thermophilic stage North American rules "
                                     "require for pathogen reduction.", "pubmed-27499290-vermi-ecoli",
                                     "SUPPORTED", "abstract")}),
    # --- Utilities: bathing ---------------------------------------------------
    T("bath-shower-tmv", "san-bathing", "Shower with thermostatic mixing valve",
      "A shower fed with hot and cold water through a thermostatic mixing valve that holds a safe "
      "outlet temperature and shuts off if the cold supply fails, on a slip-resistant floor draining "
      "to the greywater system; valves checked and descaled regularly (HSE HSG274).", "purchase", "B6",
      "E5", False,
      ["A stuck or scaled valve allowing scalding water.",
       "Little-used shower heads growing Legionella: flush them.", "Slips on wet floors."],
      ["hot water supply"],
      {"failures_documented": A("Mixing valves can fail and are checked regularly.", E["HSG274"])}),
    T("bath-sauna", "san-bathing", "Sauna (wood-fired or electric stove)",
      "A small insulated room heated to 70-100 °C by a wood-fired stove with a chimney or an electric "
      "heater, with water thrown on stones, for bathing and washing; stoves are tested to EN 15821 "
      "(wood) or IEC 60335-2-53 (electric) and installed with the maker's clearances.", "purchase",
      "B1-B6", "E5", True,
      ["Fire from stoves too close to combustibles or flues not swept.",
       "Carbon monoxide from wood stoves with poor draught or ventilation.",
       "Heat illness, especially with alcohol."],
      ["chimney sweeping for wood stoves"],
      {"real_world_operation": A("Stoves and heaters tested under European and IEC standards.",
                                 "en-15821-sauna-stoves")}),
]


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
    problems = []
    new_src = [s for s in SOURCES if s["key"] not in have]
    keys = have | {s["key"] for s in SOURCES}
    for key in EXISTING.values():
        if key not in have:
            problems.append(f"existing source missing: {key}")
    codes = [t["code"] for t in TECHS]
    for c in sorted({c for c in codes if codes.count(c) > 1}):
        problems.append(f"code twice: {c}")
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
             f"capabilities {len({t['capability'] for t in TECHS})}"]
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
                  "note": f"rollback of technology gaps {DAY}"})
            n += 1
    print("rejected", n, "technologies; update", done["update"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
