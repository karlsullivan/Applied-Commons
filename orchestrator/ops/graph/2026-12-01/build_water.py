"""Water catalogue entries assessed for comparison (bootstrap, evidence,
validation, comparison fields), placed on the existing safe-drinking-water
map's capabilities (resolved by name at import) plus two missing treatment
capabilities. Writes water.json, a candidate GraphUpdate."""
import json

BY = "claude-assistant (prepared for the maintainer, 2026-12-01)"

def S(key, title, uri, family="web", source_type="web", q="medium", auth="unknown", lic="unknown", rev=None):
    d = dict(key=key, family=family, source_type=source_type, title=title, uri=uri,
             source_quality=q, source_authority=auth, license_original=lic)
    if rev: d["revision"] = rev
    return d

SOURCES = [
    S("cawst-bsf-manual-2009", "CAWST Biosand Filter Manual, Version 10 (Sept 2009)",
      "https://www3.ctahr.hawaii.edu/hawaiirain/Library/Guides&Manuals/CAWST%20files/Biosand%20Filter%20Manual_Version%2010_Sep%2009[1].pdf",
      family="cawst", source_type="book_manual", q="high", auth="established-reference", lic="CC BY 3.0"),
    S("cawst-bsf-factsheet-2009", "CAWST Biosand Filter Fact Sheet (academic), Oct 2009",
      "https://sswm.info/sites/default/files/reference_attachments/CAWST%202009%20Biosand%20Filter%20Fact%20Sheet%20academic_1.pdf",
      family="cawst", source_type="technical_collection", q="high", auth="established-reference"),
    S("cmwg-2011", "Best Practice Recommendations for Local Manufacturing of Ceramic Pot Filters (CMWG / CDC, 2011)",
      "https://nl.ircwash.org/sites/default/files/CMWG-2011-Best.pdf", family="cmwg", source_type="established_engineering",
      q="high", auth="established-reference"),
    S("lowtechlab-ceramic", "Low-tech Lab: Ceramic water filter tutorial", "https://wiki.lowtechlab.org/wiki/Filtre_à_eau_céramique/en",
      family="low-tech-lab", source_type="mediawiki", q="medium", auth="practitioner", lic="CC BY-SA"),
    S("ahfc-cistern-manual", "Water Cistern Construction for Small Houses (AHFC/UAF HCM-01557; NBI A 515.161)",
      "https://www.ahfc.us/iceimages/manuals/building_manual_ap_4_water_cistern.pdf", family="ahfc-uaf",
      source_type="book_manual", q="high", auth="established-reference"),
    S("cchrc-rainwater-bmp-2003", "Best Management Practices for Rainwater Catchment Systems in Alaska (CCHRC, 2003)",
      "https://www3.ctahr.hawaii.edu/hawaiirain/Library/Guides&Manuals/Alaska_Best_Mgmt_Practices_for_Rainwater_Catchment.pdf",
      family="cchrc", source_type="book_manual", q="high", auth="established-reference"),
    S("gh-aguaclara", "AguaClara-Reach/aguaclara", "https://github.com/AguaClara-Reach/aguaclara", family="git", source_type="git",
      q="high", auth="established-reference", lic="MIT", rev="9bfaaa4e33550382e060ff0e467d9794faea76c8"),
    S("gh-potpress", "BoujeeEnjinia1701/potpress", "https://github.com/BoujeeEnjinia1701/potpress", family="git", source_type="git",
      q="medium", auth="practitioner", lic="CERN-OHL-S-2.0 / MIT", rev="3e5f15e0c52fcfcd3525c8199cfe51e5c13b0370"),
    S("gh-techposts-level", "Techposts/solar-water-level-sensor", "https://github.com/Techposts/solar-water-level-sensor",
      family="git", source_type="git", q="low", auth="community"),
    S("gh-kane-level", "kane5432/ESP32-Water-Level-Sensor", "https://github.com/kane5432/ESP32-Water-Level-Sensor",
      family="git", source_type="git", q="low", auth="community"),
    S("gh-knowflow", "KnowFlow/KnowFlow_AWM", "https://github.com/KnowFlow/KnowFlow_AWM", family="git", source_type="git",
      q="medium", auth="community"),
    S("gh-irrigation-unlimited", "rgc99/irrigation_unlimited", "https://github.com/rgc99/irrigation_unlimited", family="git",
      source_type="git", q="medium", auth="community", lic="MIT"),
    S("gh-sip", "Dan-in-CA/SIP", "https://github.com/Dan-in-CA/SIP", family="git", source_type="git", q="medium", auth="community"),
    S("gh-usepa-wtm", "USEPA/Water_Treatment_Models", "https://github.com/USEPA/Water_Treatment_Models", family="git",
      source_type="git", q="medium", auth="established-reference", lic="MIT"),
    S("gh-watertap", "watertap-org/watertap", "https://github.com/watertap-org/watertap", family="git", source_type="git",
      q="high", auth="established-reference"),
]

CAPS = [
    dict(code="water-household-treatment", name="Household water treatment",
         description="Treating water at the point of use (filtration, disposinfection, safe storage) so that it meets the microbial threshold at the cup.".replace("disposinfection", "disinfection"),
         purpose="Safe drinking water where the source or distribution is not safe.", bootstrap_level="B0-B2",
         confidence="high", safety_critical=True,
         failure_modes=["recontamination in storage", "flow too fast in filters", "no residual protection"]),
    dict(code="water-community-treatment", name="Community water treatment",
         description="Treating water for a community at a plant: coagulation, flocculation, sedimentation, filtration and disinfection.",
         purpose="Safe piped water for many households.", bootstrap_level="B2-B5", confidence="high", safety_critical=True),
    dict(code="water-system-monitoring", name="Water system monitoring",
         description="Measuring tank levels, flows and pump status so water systems are run and repaired in time.",
         purpose="Keep supply reliable.", bootstrap_level="B6", confidence="medium"),
    dict(code="irrigation-control", name="Irrigation scheduling and control",
         description="Controllers and software that schedule valves and pumps for irrigation.", purpose="Water crops efficiently.",
         bootstrap_level="B6", confidence="medium"),
]
LINKS = [
    dict(capability="water-household-treatment", category="Water", relevance="required", state="SUPPORTED",
         source="cawst-bsf-factsheet-2009", note="Point-of-use treatment to the microbial threshold"),
    dict(capability="water-community-treatment", category="Water", relevance="required", state="INFERRED"),
    dict(capability="water-system-monitoring", category="Water", relevance="supporting", state="INFERRED"),
    dict(capability="water-system-monitoring", category="Instrumentation and control", relevance="required", state="INFERRED"),
    dict(capability="irrigation-control", category="Food and nutrition", relevance="supporting", state="INFERRED"),
    dict(capability="irrigation-control", category="Water", relevance="supporting", state="INFERRED"),
]
DEPS = [
    dict(capability="water-household-treatment", requires="@cap:Safe water storage", kind="requires", state="INFERRED",
         note="Treated water must be stored safely to stay safe."),
    dict(capability="water-community-treatment", requires="@cap:Water distribution", kind="benefits-from", state="INFERRED"),
    dict(capability="water-community-treatment", requires="@cap:Water-quality testing", kind="requires", state="INFERRED"),
]

def A(answer, state="SUPPORTED", source=None, locator=""):
    return {"answer": answer, "state": state, "source": source, "locator": locator}

def I(**k):
    k.setdefault("role", "candidate_implementation")
    return k

IMPLS = [
    I(code="water-cawst-biosand-v10", capability="water-household-treatment", name="CAWST Version 10 concrete biosand filter",
      description="Concrete 30 x 30 x 90 cm filter (~95 kg), 0.7 mm filtration sand under 5 cm standing water, target 0.4 L/min; US$12-40 per filter, 30+ year life. AC build pack prepared 2026-12-01.",
      pathway="fabricate", bootstrap_level="B1-B2", evidence_maturity="E4",
      validation={"measured_performance": A("Bacteria up to 96.5% (lab), 87.9-98.5% (field); protozoa >99.9% (lab); turbidity to <1 NTU.", source="cawst-bsf-factsheet-2009"),
                  "maintenance_experience": A("Swirl-and-dump maintenance; units still performing after 10+ years.", source="cawst-bsf-factsheet-2009"),
                  "failures_documented": A("Flow too fast or slow, biolayer damage, cracks; troubleshooting tables in manual.", source="cawst-bsf-manual-2009"),
                  "next_level_evidence": A("Not rated under the WHO HWTS performance scheme in sources read; does not reliably reach zero E. coli alone.", state="INFERRED")},
      comparison={"capital": "US$12-40 per filter (2009)", "skills": "concrete work, sieving", "materials": "cement, local sand and gravel, steel mould (shared)",
                  "energy": "none", "repairability": "high", "field_history": "established, widely deployed"},
      licence_class="open", safety_critical=True, project="Biosand Filter - public open design manual (CAWST / Dr. Manz)"),
    I(code="water-ceramic-pot-filter", capability="water-household-treatment", name="Silver-treated ceramic pot filter (Potters for Peace type)",
      description="Pressed clay and sawdust/rice-husk pot fired ~900 C, flow 1.5-3 L/h, ~64 mg silver per filter, in a food-grade receptacle with tap; small-factory production. AC build pack prepared 2026-12-01.",
      pathway="fabricate", bootstrap_level="B1-B2", evidence_maturity="E4",
      validation={"built_repeatedly": A("18 factories surveyed by CMWG (2011); PotPress README separately cites 50+ factories in 30+ countries.", source="cmwg-2011"),
                  "measured_performance": A("CMWG recommends testing 1% of filters at the factory and 0.1% in a laboratory against a 2-log target; surveyed factories tested 0.2-15%.", source="cmwg-2011", locator="Ch. 10"),
                  "failures_documented": A("Average 12% factory failure rate (2-27%); breakage and slow flow are main reasons for disuse.", source="cmwg-2011")},
      comparison={"capital": "factory start-up US$1,000-30,000", "skills": "pottery, kiln firing, QC", "materials": "local clay, burn-out, silver",
                  "energy": "kiln fuel", "field_history": "since 1981 (Guatemala), many countries"},
      licence_class="share-alike", safety_critical=True, project="Low-tech Lab - Ceramic water filter (open build wiki)"),
    I(code="water-potpress", capability="water-household-treatment", name="PotPress open hydraulic press for ceramic filters",
      description="Parametric press, moulds and QC flow-test jig (CERN-OHL-S-2.0); TRL 3, paper proof of concept; US$1,060 value-engineering target vs US$3,000-3,500 commercial presses.",
      pathway="experimental", role="alternative", bootstrap_level="B3", evidence_maturity="E0",
      validation={"built": A("Not built: TRL 3 (proof of concept on paper).", source="gh-potpress")},
      comparison={"capital": "~US$1,060 target", "skills": "welding, foundry (moulds)", "field_history": "none"},
      licence_class="share-alike", project="PotPress - open-hardware press for silver-treated ceramic pot filters (GitHub)"),
    I(code="water-aguaclara-design", capability="water-community-treatment", name="AguaClara gravity-powered treatment plant design (aguaclara package)",
      description="Python package for designing AguaClara plant components (CDC coagulant dosing, flocculator, sedimentor, filter, LFOM); no disinfection module. Installed and tested by the assistant 2026-12-01: 474 of 476 tests pass.",
      pathway="other", bootstrap_level="B6", evidence_maturity="E3",
      validation={"built": A("Package installs and designs a 40 L/s plant from the README example.", source="gh-aguaclara"),
                  "real_world_operation": A("AguaClara Reach reports 26+ community plants (catalogue summary; not retrieved here).", state="INFERRED")},
      comparison={"skills": "water-treatment engineering, Python", "energy": "plants are gravity powered (per project)"},
      licence_class="open", safety_critical=True, project="AguaClara - open-source Python water-treatment design package (GitHub)"),
    I(code="water-usepa-treatment-models", capability="water-community-treatment", name="USEPA Water Treatment Models (GAC, ion exchange)",
      description="Python and R/Shiny models for granular and powdered activated carbon and ion exchange; draft status, not reviewed by EPA. Companion ETDOT repository archived (Jan 2026).",
      pathway="other", role="alternative", bootstrap_level="B6", evidence_maturity="E1-E2",
      validation={"independently_verified": A("'Draft' state, not reviewed or cleared by US EPA.", source="gh-usepa-wtm")},
      licence_class="open", project="USEPA Water Treatment Models"),
    I(code="water-watertap", capability="water-community-treatment", name="WaterTAP treatment process modelling",
      description="NAWI water-treatment techno-economic modelling platform with a graphical flowsheet processor; actively maintained (Nov 2026).",
      pathway="other", role="alternative", bootstrap_level="B6", evidence_maturity="E3",
      validation={"built": A("Maintained release with installers, tutorials and documentation.", source="gh-watertap")},
      comparison={"skills": "process engineering"}, licence_class="unknown", project="WaterTAP"),
    I(code="water-ahfc-cold-cistern", capability="@cap:Safe water storage", name="Cold-climate household rainwater cistern (NBI/UAF)",
      description="Two-compartment 20-30 m3 year-round cistern (concrete, masonry, liner or GRP/PE), insulated with XPS, thermostatic heat tape (~10 W/m2 of tank, 2-4 W/m at intake), sensor in tank, winter filter bypass. AC build pack prepared 2026-12-01.",
      pathway="practice", bootstrap_level="B1-B5", evidence_maturity="E4",
      validation={"built_repeatedly": A("Norwegian Building Research Institute building-detail sheet (1978) adapted for Alaska (1989).", source="ahfc-cistern-manual"),
                  "maintenance_experience": A("Annual cleaning; gutters spring and autumn; concrete tanks checked yearly.", source="cchrc-rainwater-bmp-2003")},
      comparison={"capital": "tank-size dependent (no figures)", "skills": "concrete or tank installation, plumbing, electrical (heat tape)",
                  "energy": "heat tape in winter", "field_history": "Norway and Alaska cold climates"},
      licence_class="unknown", project="AHFC / NBI Water Cistern Construction Manual (sub-freezing, open government PDF)"),
    I(code="water-first-flush-68mm-print", capability="@cap:Water source development", name="3D-printed 68 mm first-flush diverter (MakerWorld)",
      description="Float-ball first-flush chamber for 68 mm downpipes; print model only. MakerWorld not retrievable this session.",
      pathway="fabricate", bootstrap_level="B6", evidence_maturity="E0-E1",
      validation={"built": A("Unknown; no build or test documentation found.", state="UNKNOWN")},
      licence_class="unknown", project="Rainwater First Flush System (68 mm) - open 3D-printed diverter (MakerWorld)"),
    I(code="water-knowflow-meter", capability="@cap:Water-quality testing", name="KnowFlow open water-quality meter",
      description="Arduino/ESP32 meter for temperature, pH, ORP, conductivity and dissolved oxygen with SD logging; DFRobot sells a starter kit. Does not measure faecal indicators, so it cannot verify the drinking-water threshold.",
      pathway="fabricate", bootstrap_level="B6", evidence_maturity="E2-E3",
      validation={"built_repeatedly": A("Commercial starter kit and an 8-week course.", source="gh-knowflow")},
      comparison={"external_dependencies": "DFRobot / Atlas Scientific sensors", "skills": "Arduino"},
      licence_class="none", project="KnowFlow"),
    I(code="water-esp32-level-sensor", capability="water-system-monitoring", name="Solar ESP32 ultrasonic tank-level sensor",
      description="ESP32-C3 with AJ-SR04M ultrasonic sensor, small solar panel and Li-ion cell, ESPHome to Home Assistant; one version reports 6 months of reliable outdoor operation.",
      pathway="fabricate", bootstrap_level="B6", evidence_maturity="E1-E2",
      validation={"real_world_operation": A("'Installed and tested for over 6 months'.", source="gh-techposts-level"),
                  "independently_reproduced": A("Second independent repository with the same approach.", source="gh-kane-level")},
      comparison={"capital": "low (hobby parts)", "skills": "ESPHome", "external_dependencies": "Home Assistant server"},
      licence_class="open", project="ESP32 Water Level Sensor"),
    I(code="irr-irrigation-unlimited", capability="irrigation-control", name="Irrigation Unlimited (Home Assistant integration)",
      description="Home Assistant integration for multi-controller irrigation scheduling (sun events, crontab, sequences, volume); maintained (June 2026).",
      pathway="other", bootstrap_level="B6", evidence_maturity="E3",
      validation={"built": A("Released via HACS with full configuration documentation.", source="gh-irrigation-unlimited")},
      licence_class="open", project="Irrigation Unlimited"),
    I(code="irr-sip", capability="irrigation-control", name="SIP Sustainable Irrigation Platform",
      description="Raspberry Pi Python irrigation controller with web UI, plugins, MQTT and relay boards; maintained (Nov 2026). No licence file at the repository root.",
      pathway="other", bootstrap_level="B6", evidence_maturity="E3",
      validation={"built": A("Mature project, version 5 on Python 3, tested on most Raspberry Pi models.", source="gh-sip")},
      licence_class="unknown", project="SIP (Sustainable Irrigation Platform)"),
]
NOT_MAPPED = {"Afridev / India Mark II public-domain handpumps (RWSN)": "already on the safe-water map (Water lifting) with a build pack",
              "WasteWater (Modelica library)": "assessed in sanitation.json (excreta treatment)"}

update = dict(origin="maintainer", proposed_by=BY,
              summary="Water catalogue entries assessed for bootstrap, evidence and comparison, placed on the safe-drinking-water map; adds the missing household and community treatment capabilities.",
              sources=SOURCES, needs=[], capabilities=CAPS, links=LINKS, dependencies=DEPS, implementations=IMPLS, assessments=[])
json.dump({"update": update, "not_mapped": NOT_MAPPED}, open("water.json", "w"), indent=1, ensure_ascii=False)
print(len(CAPS), "capabilities,", len(IMPLS), "implementations")
