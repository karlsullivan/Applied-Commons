"""Three more capability maps for the farm list, as candidate GraphUpdates:
- health_safety.json: household health, first aid and home safety in a
  rural cold-climate home (Physical and mental health / Personal safety);
- communications.json: connectivity, warnings and offline information for
  a rural household (Communications and information);
- transport.json: transport, traction and shared farm power (Transport and
  logistics; OSE Power Cube and Universal Rotor, production library CAP31).
Medical devices are deliberately not mapped: they need independent review."""
import json

BY = "claude-assistant (prepared for the maintainer, 2026-12-01)"

def S(key, title, uri, family="web", source_type="web", q="medium", auth="unknown", lic="unknown"):
    return dict(key=key, family=family, source_type=source_type, title=title, uri=uri,
                source_quality=q, source_authority=auth, license_original=lic)

def A(answer, state="SUPPORTED", source=None, locator=""):
    return {"answer": answer, "state": state, "source": source, "locator": locator}

def I(**k):
    k.setdefault("role", "candidate_implementation")
    return k

def cap(code, name, description, purpose, boot, **kw):
    return dict(code=code, name=name, description=description, purpose=purpose, bootstrap_level=boot, **kw)

def link(capability, need, category, relevance="required"):
    return dict(capability=capability, need=need, category=category, relevance=relevance, state="INFERRED")

def write(fname, summary, sources, need, caps, links, deps, impls, not_mapped):
    u = dict(origin="maintainer", proposed_by=BY, summary=summary, sources=sources, needs=[need],
             capabilities=caps, links=links, dependencies=deps, implementations=impls, assessments=[])
    json.dump({"update": u, "not_mapped": not_mapped}, open(fname, "w"), indent=1, ensure_ascii=False)
    print(fname, len(caps), "capabilities,", len(impls), "implementations")

# =========================================================== health and safety
H = "Physical and mental health"
HS_SOURCES = [
    S("ifrc-first-aid-guidelines-2020", "IFRC/ICRC International First Aid, Resuscitation and Education Guidelines 2020",
      "https://www.ifrc.org/sites/default/files/2022-02/EN_GFARC_GUIDELINES_2020.pdf", family="ifrc", source_type="guideline",
      q="high", auth="established-reference"),
    S("hesperian-wtnd-2025", "Where There Is No Doctor 2025 (Hesperian Health Guides), front matter and open copyright terms",
      "https://hesperian.org/wp-content/uploads/pdf/en_wtnd_2025/en_wtnd_2025_fm.pdf", family="hesperian", source_type="book_manual",
      q="high", auth="established-reference", lic="Hesperian open copyright (non-commercial)"),
    S("ecdc-tbe-estonia", "Country profile: Estonia. Tick-borne encephalitis (ECDC)",
      "https://www.ecdc.europa.eu/en/publications-data/country-profile-estonia-tick-borne-encephalitis-tbe", family="ecdc",
      q="high", auth="government"),
    S("err-tbe-vaccines-2024", "Vaccines available against tick-borne encephalitis (ERR News, 8 June 2024)",
      "https://news.err.ee/1609365467/vaccines-available-against-tick-borne-encephalitis", family="err", source_type="news",
      q="medium", auth="news"),
    S("baltictimes-co-detectors-2020", "Estonian parliament passes bill making carbon monoxide detectors mandatory (Baltic Times, Dec 2020)",
      "https://www.baltictimes.com/estonian_parlt_passes_bill_making_carbon_monoxide_detectors_mandatory", family="baltictimes",
      source_type="news", q="medium", auth="news"),
    S("egt-radon-risk", "Natural radon risk (Geological Survey of Estonia)",
      "https://www.egt.ee/en/fields-activity-and-objectives/geology-and-environment/natural-radon-risk", family="egt",
      q="high", auth="government"),
    S("evs-840-2023", "EVS 840:2023 Radon protection in new and existing buildings (Estonian Centre for Standardisation)",
      "https://www.evs.ee/en/evs-840-2023", family="evs", source_type="standard", q="high", auth="standards-body", lic="copyright (sold)"),
    S("ssm-nordic-radon-2024", "Overview of radon management in the Nordic countries (SSM report 2024:01)",
      "https://www.stralsakerhetsmyndigheten.se/contentassets/1bb4464534fc41689fc149cc931b0435/012024-overview-of-radon-management-in-the-nordic-countries.pdf",
      family="ssm", source_type="report", q="high", auth="government"),
]
HS_NEED = dict(
    code="household-health-and-home-safety", category=H,
    name="Stay healthy and safe at home far from services",
    desired_state="A household far from a hospital can give effective first aid, prevent the common local health risks, keep the home free of fire, carbon monoxide and radon hazards, and know what to do until help arrives.",
    minimum_threshold="At least one adult trained in first aid to current IFRC-based guidelines, a stocked first aid kit, working smoke alarms, and a carbon monoxide alarm wherever solid fuel is burned (mandatory in Estonia).",
    baseline_threshold="Two or more trained adults; an offline medical reference; vaccinations for local endemic risks (tick-borne encephalitis in Estonia); radon measured in living spaces and kept below the reference level.",
    improved_threshold="Wilderness/remote first aid skills, a plan for evacuation and contact in winter, and neighbours trained as a mutual-aid group.",
    improvements=["remote and wilderness first aid", "telemedicine access", "community first responders"],
    baseline_status="partial",
    baseline_note="Thresholds compiled by the assistant from the IFRC guidelines, Estonian law on CO alarms and Estonian radon guidance; the maintainer should confirm them.",
)
HS_CAPS = [
    cap("health-first-aid", "First aid and emergency response", "Recognising and treating injuries and sudden illness until professional care arrives, including CPR, bleeding control, burns and hypothermia.",
        "Keep people alive and stable far from a hospital.", "B0-B5", confidence="high", safety_critical=True),
    cap("health-offline-reference", "Offline health reference", "Medical references usable without internet: books and offline encyclopedias.",
        "Know what to do when no clinician is reachable.", "B0-B6", confidence="high"),
    cap("health-tick-borne-disease-prevention", "Tick-borne disease prevention", "Vaccination against tick-borne encephalitis, tick checks and removal, and recognising Lyme disease.",
        "Prevent the main outdoor infection risk in Estonia.", "B5-B7", confidence="high"),
    cap("safety-fire-co-alarms", "Smoke and carbon monoxide alarms", "Detecting fire and carbon monoxide in homes heated with wood or other solid fuel.",
        "Warn early enough to escape.", "B6-B7", confidence="high", safety_critical=True),
    cap("safety-radon", "Radon measurement and protection", "Measuring indoor radon and building or retrofitting to keep it low: sealed slab, radon barrier, sub-slab ventilation, ventilation.",
        "Avoid long-term lung-cancer risk from ground radon.", "B3-B6", confidence="high", safety_critical=True),
]
HS_LINKS = [link(c["code"], HS_NEED["code"], H) for c in HS_CAPS]
HS_LINKS += [dict(capability=c, category="Personal safety and protection", relevance="required", state="INFERRED")
             for c in ("safety-fire-co-alarms", "health-first-aid")]
HS_LINKS += [dict(capability="safety-radon", category="Shelter and thermal comfort", relevance="required", state="INFERRED")]
HS_DEPS = [
    dict(capability="space-heating-cold-climate", requires="safety-fire-co-alarms", kind="requires", state="SUPPORTED",
         source="baltictimes-co-detectors-2020", note="CO detectors are mandatory in Estonian buildings heated with solid fuel."),
    dict(capability="safety-radon", requires="shel-frost-safe-foundation", kind="benefits-from", state="SUPPORTED", source="evs-840-2023",
         note="Radon protection is designed into the foundation and slab of a new building."),
    dict(capability="safety-radon", requires="shel-ventilation-moisture", kind="benefits-from", state="INFERRED"),
    dict(capability="health-offline-reference", requires="comms-offline-knowledge", kind="benefits-from", state="INFERRED"),
]
HS_IMPLS = [
    I(code="fa-ifrc-course", capability="health-first-aid", name="First aid course to IFRC-based guidelines (Red Cross national societies)",
      description="Courses built on the IFRC/ICRC International First Aid, Resuscitation and Education Guidelines 2020, which replaced the 2016 edition; a 2025 edition has since been published.",
      pathway="practice", role="baseline", bootstrap_level="B0", evidence_maturity="E5",
      validation={"real_world_operation": A("Guidelines used by Red Cross and Red Crescent first aid programmes worldwide.", source="ifrc-first-aid-guidelines-2020"),
                  "next_level_evidence": A("Course completion by two adults in the household.", state="INFERRED")},
      comparison={"capital": "course fee", "skills": "first aid", "time": "1-2 days, refresh every 2-3 years"}, licence_class="restricted"),
    I(code="fa-kit-purchased", capability="health-first-aid", name="Stocked first aid kit (home, vehicle and workshop)",
      description="Commercial kit plus additions for farm and workshop injuries (large dressings, burns gel, tourniquet). No source attached: commodity.",
      pathway="purchase", bootstrap_level="B6-B7", evidence_maturity="E5",
      validation={"conventional_alternative": A("Conventional route.", state="INFERRED")}, licence_class="restricted"),
    I(code="ref-where-there-is-no-doctor", capability="health-offline-reference", name="Where There Is No Doctor (Hesperian)",
      description="Village health handbook in print since 1977, revised 1992, 22nd updated printing 2025; free to copy and adapt for non-commercial use under Hesperian's open copyright.",
      pathway="practice", role="baseline", bootstrap_level="B0", evidence_maturity="E4",
      validation={"built_repeatedly": A("22 printings since 1977; first ebook 2013.", source="hesperian-wtnd-2025")},
      comparison={"capital": "free download or book price", "external_dependencies": "none once printed"}, licence_class="non-commercial"),
    I(code="ref-wikimed-kiwix", capability="health-offline-reference", name="Offline medical Wikipedia (Wiki Project Med app on Kiwix)",
      description="Medicine, anatomy, medication and sanitation articles offline; English about 1.2 GB; 10 languages (not Estonian).",
      pathway="other", bootstrap_level="B6", evidence_maturity="E4",
      validation={"real_world_operation": A("Offline app built on Kiwix, in 10 languages.", source="wikimed-app")},
      comparison={"external_dependencies": "phone, tablet or computer"}, licence_class="share-alike", project="Kiwix"),
    I(code="tick-tbe-vaccination", capability="health-tick-borne-disease-prevention", name="Tick-borne encephalitis vaccination",
      description="Estonia reports 150-250 TBE cases a year, among the highest rates in Europe, mostly in the west; vaccine sold at pharmacies for about EUR 39-44 a dose (2024), recommended even for city dwellers with pets.",
      pathway="practice", role="baseline", bootstrap_level="B7", evidence_maturity="E5",
      validation={"real_world_operation": A("150-250 cases a year; among Europe's highest incidence.", source="ecdc-tbe-estonia"),
                  "conventional_alternative": A("Vaccines available through pharmacies; cost about EUR 39-44.", source="err-tbe-vaccines-2024")},
      comparison={"capital": "about EUR 40 per dose per person (2024)", "time": "course of doses before tick season"}, licence_class="none"),
    I(code="tick-checks-removal", capability="health-tick-borne-disease-prevention", name="Daily tick checks, removal and Lyme awareness",
      description="Check skin and pets after outdoor work, remove ticks early, watch for erythema migrans. No vaccine exists for Lyme disease. No source attached in this update.",
      pathway="practice", bootstrap_level="B0", evidence_maturity="E4",
      validation={"conventional_alternative": A("Standard public-health advice.", state="INFERRED")}, licence_class="none"),
    I(code="alarm-smoke-co", capability="safety-fire-co-alarms", name="Smoke alarms and carbon monoxide alarms",
      description="Commercial alarms; Estonia made CO detectors mandatory in buildings heated with solid fuel (law passed December 2020).",
      pathway="purchase", role="baseline", bootstrap_level="B7", evidence_maturity="E5",
      validation={"conventional_alternative": A("Mandatory in solid-fuel-heated buildings in Estonia.", source="baltictimes-co-detectors-2020")},
      comparison={"capital": "low", "repairability": "replace units at end of life"}, licence_class="restricted", safety_critical=True),
    I(code="radon-measure-and-protect", capability="safety-radon", name="Radon measurement and radon-safe construction (EVS 840)",
      description="Radon is in soil almost everywhere in Estonia, with high risk in the North Estonian Klint zone and parts of Central and Southern Estonia; EVS 840:2023 gives radon-protective measures for new and existing buildings. Measure with long-term detectors over winter.",
      pathway="practice", role="baseline", bootstrap_level="B3-B6", evidence_maturity="E4",
      validation={"real_world_operation": A("Parts of Central and Southern Estonia have high radon risk; barriers can be built in during construction.", source="egt-radon-risk"),
                  "conventional_alternative": A("National standard for radon protection, valid from 16 Oct 2023.", source="evs-840-2023"),
                  "measured_performance": A("Neighbouring reference levels: Finland 200 Bq/m3 for new buildings, Sweden 200, Norway 200 with mandatory barrier and sump.", source="ssm-nordic-radon-2024")},
      comparison={"capital": "low if built in, higher as a retrofit", "skills": "detailing the slab and membrane"}, licence_class="restricted", safety_critical=True),
]
HS_NOT_MAPPED = {
    "Card/IO (card-io-ecg)": "medical device: needs a separate, independently reviewed medical map",
    "SoundCardECG + tinyPulsePPG": "medical device: needs a separate, independently reviewed medical map",
    "OpenO2": "oxygen concentrator repair for health systems, not a household need",
    "RespiraWorks Ventilator": "medical device: needs a separate, independently reviewed medical map",
    "Community Health Toolkit / OpenMRS / CommCare / DHIS2 / Hikma Health": "clinic and health-worker software, not a household need",
}

# =========================================================== communications
C = "Communications and information"
CM_SOURCES = [
    S("wikimed-app", "Wiki Project Med offline medical app (built on Kiwix)", "https://meta.wikimedia.org/wiki/Wiki_Project_Med/App",
      family="wikimedia", source_type="mediawiki", q="medium", auth="community", lic="CC BY-SA"),
    S("err-rural-internet-2026", "Households without fibre look for ways to get online (ERR, 12 April 2026, in Estonian)",
      "https://www.err.ee/1609993849/valguskaablita-majapidamised-otsivad-lahendusi-internetiuhenduse-saamiseks", family="err",
      source_type="news", q="medium", auth="news"),
    S("kriis-threat-alert", "Threat alert: EE-ALARM (Estonian Government crisis portal)", "https://www.kriis.ee/en/threat-alert",
      family="kriis", q="high", auth="government"),
    S("meshtastic-lora-config", "Meshtastic LoRa configuration (regions, duty cycle, power)", "https://meshtastic.org/docs/configuration/radio/lora",
      family="meshtastic", source_type="technical_collection", q="medium", auth="project", lic="GPL-3.0"),
    S("apnic-librerouter-2018", "LibreRouter: powering community networks with free and open hardware (APNIC blog, Dec 2018)",
      "https://blog.apnic.net/2018/12/18/librerouter-powering-community-networks-with-free-and-open-hardware/", family="apnic",
      q="medium", auth="practitioner"),
    S("osm-wiki-organic-maps", "Organic Maps (OpenStreetMap wiki)", "https://wiki.openstreetmap.org/wiki/Organic_Maps",
      family="osm-wiki", source_type="mediawiki", q="medium", auth="community"),
]
CM_NEED = dict(
    code="rural-communication-and-information", category=C,
    name="Stay connected, warned and informed in a rural home",
    desired_state="A rural household can reach emergency services and family, receive public warnings, work online, keep in touch across the property and with neighbours when networks fail, and keep essential information offline.",
    minimum_threshold="A phone that reaches 112 and receives EE-ALARM SMS warnings at the property.",
    baseline_threshold="Broadband of roughly 30 Mbps or better at the house (the level rural users describe as adequate for home use), a network covering the house, barns and workshop, and offline maps and references.",
    improved_threshold="Two independent internet paths, an off-grid messaging mesh with neighbours, and a long-range sensor network across the property.",
    improvements=["redundant backhaul", "off-grid mesh messaging", "LoRaWAN sensors"],
    baseline_status="partial",
    baseline_note="No formal standard used; thresholds are an assistant proposal based on Estonian warning channels and rural users' reports.",
)
CM_CAPS = [
    cap("comms-internet-backhaul", "Internet connection to a rural property", "Fibre, mobile 4G/5G, fixed wireless or satellite links into the property.",
        "Work, services and family contact.", "B6-B7", confidence="high"),
    cap("comms-site-network", "Property-wide network", "Wi-Fi, point-to-point bridges and mesh nodes linking the house, barns, workshop and sensors.",
        "Use the connection and devices anywhere on the land.", "B6", confidence="high"),
    cap("comms-offgrid-messaging", "Off-grid messaging", "Text messaging and location sharing that works without mobile networks or internet, using LoRa radios.",
        "Stay in touch on the land and with neighbours during outages.", "B6", confidence="high"),
    cap("comms-public-warning", "Receiving public warnings", "Getting national and local emergency warnings: SMS, cell broadcast, sirens, radio.",
        "Act in time on storms, fires, outages or military threats.", "B7", confidence="high"),
    cap("comms-sensor-network", "Long-range sensor network (LoRaWAN)", "Low-power radio links for sensors on tanks, cellars, greenhouses and gates across the property.",
        "Monitor the farm without cables or Wi-Fi coverage.", "B6", confidence="medium"),
    cap("comms-offline-knowledge", "Offline maps and knowledge", "Maps, navigation, encyclopedias and manuals kept on local devices.",
        "Work when the internet is down.", "B6", confidence="high"),
]
CM_LINKS = [link(c["code"], CM_NEED["code"], C) for c in CM_CAPS]
CM_LINKS += [dict(capability="comms-public-warning", category="Personal safety and protection", relevance="required", state="INFERRED"),
             dict(capability="comms-internet-backhaul", category="Continuity of essential services", relevance="supporting", state="INFERRED"),
             dict(capability="comms-sensor-network", category="Instrumentation and control", relevance="supporting", state="INFERRED")]
CM_DEPS = [
    dict(capability="comms-site-network", requires="elec-power-conversion-control", kind="benefits-from", state="SUPPORTED", source="apnic-librerouter-2018",
         note="LibreRouter runs on battery, solar or mains."),
    dict(capability="store-cold-chain-monitoring", requires="comms-sensor-network", kind="benefits-from", state="INFERRED"),
    dict(capability="food-growing-environment-control", requires="comms-sensor-network", kind="benefits-from", state="INFERRED"),
]
CM_IMPLS = [
    I(code="net-mobile-4g5g", capability="comms-internet-backhaul", name="Mobile 4G/5G home internet", description="Rural users report about 30 Mbps down and 5-8 up, adequate for home use, but masts can overload at local events; plans about EUR 30 a month (2026).",
      pathway="purchase", role="baseline", bootstrap_level="B7", evidence_maturity="E5",
      validation={"real_world_operation": A("Rural Võru County household on Elisa: ~30 Mbps down.", source="err-rural-internet-2026")},
      comparison={"capital": "router", "external_dependencies": "operator mast coverage"}, licence_class="restricted"),
    I(code="net-fixed-wireless", capability="comms-internet-backhaul", name="Fixed wireless from a mast", description="Symmetrical ~100 Mbps reported in Põlva County; needs clear line of sight.",
      pathway="purchase", bootstrap_level="B7", evidence_maturity="E5",
      validation={"real_world_operation": A("~100 Mbps symmetrical, line of sight needed.", source="err-rural-internet-2026")}, licence_class="restricted"),
    I(code="net-starlink", capability="comms-internet-backhaul", name="Low-earth-orbit satellite (Starlink)", description="Rural Estonian users report it performs well; costs about the same as mobile plans (2026). A non-terrestrial second path.",
      pathway="purchase", bootstrap_level="B7", evidence_maturity="E5",
      validation={"real_world_operation": A("Rural user switched and reports good performance.", source="err-rural-internet-2026")},
      comparison={"external_dependencies": "one foreign operator", "energy": "dish draws continuous power"}, licence_class="restricted"),
    I(code="net-fibre-cofunded", capability="comms-internet-backhaul", name="Fibre connection (co-funded with neighbours)", description="Nearly 120,000 Estonian households lacked fibre in 2025; projects can stall when one landowner refuses or neighbours withdraw funding.",
      pathway="purchase", bootstrap_level="B7", evidence_maturity="E5",
      validation={"real_world_operation": A("Under EUR 30/month once connected; access depends on neighbours.", source="err-rural-internet-2026")}, licence_class="restricted"),
    I(code="net-libremesh", capability="comms-site-network", name="LibreMesh firmware and LibreRouter", description="OpenWrt-based mesh firmware with an open-hardware router (two 5 GHz long-range radios plus 2.4 GHz); runs on battery, solar or mains; prototypes in community networks in Mexico, Argentina, Canada and Spain (2018).",
      pathway="other", bootstrap_level="B6", evidence_maturity="E3",
      validation={"real_world_operation": A("Prototypes in use in community networks in four countries.", source="apnic-librerouter-2018")},
      comparison={"skills": "networking, OpenWrt"}, licence_class="share-alike", project="LibreMesh"),
    I(code="net-commodity-ptp-bridge", capability="comms-site-network", name="Commodity Wi-Fi and point-to-point bridges", description="Off-the-shelf access points and 5 GHz bridges between buildings. No source attached: commodity.",
      pathway="purchase", role="baseline", bootstrap_level="B7", evidence_maturity="E5",
      validation={"conventional_alternative": A("Conventional route.", state="INFERRED")}, licence_class="restricted"),
    I(code="mesh-meshtastic", capability="comms-offgrid-messaging", name="Meshtastic LoRa mesh", description="Off-grid encrypted text and position mesh on cheap LoRa radios; in Europe uses EU_868 (869.4-869.65 MHz) with a 10% duty cycle; range of several kilometres per hop.",
      pathway="other", role="baseline", bootstrap_level="B6", evidence_maturity="E4",
      validation={"measured_performance": A("EU_868: 869.4-869.65 MHz, 10% duty cycle, 27 dBm firmware ceiling.", source="meshtastic-lora-config")},
      comparison={"capital": "low (radios about the price of a phone case to a cheap phone)", "energy": "very low; solar nodes common"},
      licence_class="share-alike", project="Meshtastic"),
    I(code="mesh-serval", capability="comms-offgrid-messaging", name="Serval Project phone mesh", description="Phone-to-phone mesh messaging without carriers (catalogue summary; no current activity verified).",
      pathway="experimental", bootstrap_level="B6", evidence_maturity="E1-E2",
      validation={"built": A("Catalogue summary.", state="INFERRED")}, licence_class="share-alike", project="Serval Project"),
    I(code="warn-ee-alarm", capability="comms-public-warning", name="EE-ALARM warnings (SMS, sirens, media, Eesti app)", description="SMS to phones in the risk area from sender EE-ALARM; sirens mainly in towns and may not be audible indoors; cell broadcast planned for spring 2027. Verify alerts at kriis.ee or 1247.",
      pathway="other", role="baseline", bootstrap_level="B7", evidence_maturity="E5",
      validation={"real_world_operation": A("National system with SMS, sirens, media and online channels.", source="kriis-threat-alert")},
      comparison={"external_dependencies": "mobile coverage at the property"}, licence_class="none"),
    I(code="lora-ttn", capability="comms-sensor-network", name="The Things Network / The Things Stack (LoRaWAN)", description="Community LoRaWAN network and open-source network server; own gateway at the farm (catalogue summary).",
      pathway="other", bootstrap_level="B6", evidence_maturity="E4",
      validation={"real_world_operation": A("Catalogue summary: large community network in 150+ countries.", state="INFERRED")},
      licence_class="share-alike", project="The Things Network (TTN) / The Things Stack"),
    I(code="off-kiwix", capability="comms-offline-knowledge", name="Kiwix offline libraries", description="Offline Wikipedia, medical, repair and education content (ZIM files) on phones, PCs or a Raspberry Pi hotspot.",
      pathway="other", role="baseline", bootstrap_level="B6", evidence_maturity="E4",
      validation={"real_world_operation": A("Offline medical app built on Kiwix.", source="wikimed-app")}, licence_class="share-alike", project="Kiwix"),
    I(code="off-organic-maps", capability="comms-offline-knowledge", name="Organic Maps offline navigation", description="Apache-2.0 offline maps on OpenStreetMap with offline car, bike and foot routing, contour lines; forked from MAPS.ME in 2021.",
      pathway="other", bootstrap_level="B6", evidence_maturity="E4",
      validation={"real_world_operation": A("Offline routing on Android, iOS, macOS and Linux.", source="osm-wiki-organic-maps")}, licence_class="open", project="Organic Maps"),
    I(code="off-osmand", capability="comms-offline-knowledge", name="OsmAnd offline maps", description="Offline OSM maps with routing and track recording (catalogue summary).",
      pathway="other", bootstrap_level="B6", evidence_maturity="E4",
      validation={"real_world_operation": A("Catalogue summary.", state="INFERRED")}, licence_class="share-alike", project="OsmAnd"),
    I(code="off-open-meteo", capability="comms-offline-knowledge", name="Open-Meteo weather API", description="Free weather forecasts from national models for frost, snow and storm planning (catalogue summary).",
      pathway="other", bootstrap_level="B6", evidence_maturity="E4",
      validation={"real_world_operation": A("Catalogue summary.", state="INFERRED")}, licence_class="share-alike", project="Open-Meteo"),
]
CM_NOT_MAPPED = {
    "OpenBTS / OpenCellular (Telecom Infra Project)": "operator-scale cellular infrastructure, not a household need",
    "OpenEWS": "a warning platform for alerting authorities; households receive warnings through EE-ALARM",
    "playSMS / RapidPro / Kannel / Somleng": "organisation messaging platforms, not a household need",
}

# =========================================================== transport and farm power
T = "Transport and logistics"
TR_SOURCES = [
    S("popsci-lifetrac-2013", "You Built What?! A Tractor For The Apocalypse (Popular Science, April 2013)",
      "https://www.popsci.com/diy/article/2013-03/tractor-apocalypse/", family="popsci", source_type="news", q="medium", auth="news"),
    S("yukon-nortracktor-2015", "NorTrackTor: open source cold climate tractor (Arctic Automate for Yukon Research Centre, May 2015)",
      "https://emrlibrary.gov.yk.ca/emrlibrary/agriculture/nortracktor-open-source-cold-climate-tractor.pdf", family="yukon",
      source_type="report", q="high", auth="government"),
    S("lowtech-modular-cargo-cycles-2014", "Modular cargo cycles (Low-tech Magazine, May 2014)",
      "https://solar.lowtechmagazine.com/2014/05/modular-cargo-cycles/", family="lowtech", q="medium", auth="practitioner"),
    S("vesc-bldc-readme", "VESC firmware README (vedderb/bldc)", "https://raw.githubusercontent.com/vedderb/bldc/master/README.md",
      family="git", source_type="git", q="high", auth="community", lic="GPL-3.0"),
    S("wikipedia-traccar", "Traccar (Wikipedia)", "https://en.wikipedia.org/wiki/Traccar", family="wikipedia", source_type="mediawiki",
      q="medium", auth="community"),
]
TR_NEED = dict(
    code="farm-transport-and-traction", category=T,
    name="Move people, goods and materials to town and around the farm, year-round",
    desired_state="A farm household can reach town, school and services in every season, and move soil, timber, firewood, snow and loads around the property with machines it can maintain.",
    minimum_threshold="One winter-capable road vehicle and hand or small powered means to move loads on the property.",
    baseline_threshold="A loader-capable machine (compact excavator, tractor or open equivalent) for earthworks, timber and snow, plus light transport for short trips.",
    improved_threshold="Machines that run on locally made power (electric from the farm system or shared hydraulic modules) and that the household can repair from open drawings.",
    improvements=["electric drive charged from the farm", "shared hydraulic power units", "open, repairable machines"],
    baseline_status="unknown",
    baseline_note="No external standard used; thresholds are an assistant proposal.",
)
TR_CAPS = [
    cap("trans-road-vehicle", "Road vehicle for all seasons", "A car, van or pickup that reaches town in snow and spring mud; conversions to electric drive.",
        "Access to services, school and supplies.", "B6-B7", confidence="high"),
    cap("trans-light-cargo", "Light cargo transport (cargo bikes and trikes)", "Human-powered or electric-assist cargo cycles for short trips and moving loads on the property.",
        "Cheap short-distance transport in the snow-free months.", "B4-B6", confidence="high"),
    cap("trans-electric-drive-control", "Electric drive controllers", "Motor controllers and firmware for e-bikes, small vehicles and machines.",
        "Repairable electric drive.", "B6", confidence="high"),
    cap("trans-snow-travel", "Over-snow travel", "Snowmobiles and tracked vehicles for deep snow.", "Reach parts of the land in winter.", "B5-B7", confidence="medium"),
    cap("farm-traction-earthmoving", "Traction, loading and earthmoving", "Tractors, compact excavators and loaders for digging, lifting, hauling timber and clearing snow.",
        "Civil works, timber and snow on the farm.", "B4-B7", confidence="high", safety_critical=True,
        failure_modes=["rollover", "crushing", "hydraulic injection injuries"]),
    cap("farm-shared-power-modules", "Shared power modules (hydraulic and rotary)", "Engine-driven hydraulic power units and rotary drives that move between machines through quick couplers (production library CAP31).",
        "One engine serves several machines.", "B4-B6", confidence="medium", safety_critical=True),
    cap("trans-asset-tracking", "Vehicle and machine tracking", "GPS tracking of vehicles and machinery.", "Theft recovery and logistics.", "B6", confidence="medium"),
]
TR_LINKS = [link(c["code"], TR_NEED["code"], T, "required" if c["code"] in ("trans-road-vehicle", "farm-traction-earthmoving") else "supporting") for c in TR_CAPS]
TR_LINKS += [dict(capability="trans-road-vehicle", category="Mobility and independent living", relevance="required", state="INFERRED"),
             dict(capability="farm-shared-power-modules", category="Energy", relevance="supporting", state="INFERRED"),
             dict(capability="farm-shared-power-modules", category="Fabrication and tools", relevance="supporting", state="INFERRED")]
TR_DEPS = [
    dict(capability="farm-traction-earthmoving", requires="farm-shared-power-modules", kind="benefits-from", state="SUPPORTED", source="popsci-lifetrac-2013",
         note="Two Power Cubes drive LifeTrac and move to other machines."),
    dict(capability="farm-traction-earthmoving", requires="ws-metal-fabrication-welding", kind="benefits-from", state="SUPPORTED", source="yukon-nortracktor-2015",
         note="NorTrackTor frame fully welded for durability."),
    dict(capability="farm-traction-earthmoving", requires="ws-mechanical-maintenance", kind="requires", state="INFERRED"),
    dict(capability="trans-electric-drive-control", requires="elec-battery-storage", kind="requires", state="INFERRED"),
    dict(capability="trans-electric-drive-control", requires="ws-electronics-repair", kind="benefits-from", state="INFERRED"),
]
TR_IMPLS = [
    I(code="veh-used-4wd", capability="trans-road-vehicle", name="Used 4WD car, van or pickup with winter tyres", description="Conventional route; winter tyres are seasonal law in Estonia. No source attached in this update.",
      pathway="purchase", role="baseline", bootstrap_level="B7", evidence_maturity="E5",
      validation={"conventional_alternative": A("Conventional route.", state="INFERRED")}, licence_class="restricted"),
    I(code="veh-openinverter-ev-conversion", capability="trans-road-vehicle", name="EV conversion with OpenInverter (stm32-sine)", description="Open inverter firmware widely used to drive salvaged EV motors in conversions (catalogue summary); registration of conversions needs national approval.",
      pathway="recondition", bootstrap_level="B6", evidence_maturity="E2-E3",
      validation={"built": A("Catalogue summary.", state="INFERRED")}, comparison={"skills": "high-voltage electrical, vehicle engineering"},
      licence_class="share-alike", safety_critical=True, project="OpenInverter / Huebner inverter (stm32-sine)"),
    I(code="veh-woodpecker", capability="trans-road-vehicle", name="Woodpecker wooden low-speed EV (Latvia)", description="Open low-speed EV platform with a wooden frame and open electronics (catalogue summary).",
      pathway="experimental", bootstrap_level="B4-B6", evidence_maturity="E1-E2",
      validation={"built": A("Catalogue summary.", state="INFERRED")}, licence_class="unknown", project="Woodpecker"),
    I(code="cargo-xyz", capability="trans-light-cargo", name="XYZ Cargo bolted spaceframe bike and trike", description="Aluminium square tube spaceframe bolted with stainless fasteners, no welding; bike 90 kg / trike 150 kg capacity; electric hub motors optional; CC BY-NC-SA 3.0.",
      pathway="fabricate", role="baseline", bootstrap_level="B4-B5", evidence_maturity="E3",
      validation={"measured_performance": A("Bike 90 kg, trike 150 kg load; assembled versions sold.", source="lowtech-modular-cargo-cycles-2014")},
      comparison={"skills": "drill, saw, spanners", "materials": "aluminium square tube, bicycle parts"}, licence_class="non-commercial",
      project="XYZ CARGO / N55 SPACEFRAMES"),
    I(code="cargo-xtracycle", capability="trans-light-cargo", name="Xtracycle LongTail open standard", description="Longtail cargo bike standard (~100 kg) documented openly in 2008 (catalogue summary).",
      pathway="fabricate", bootstrap_level="B5", evidence_maturity="E4",
      validation={"built_repeatedly": A("Catalogue summary.", state="INFERRED")}, licence_class="unknown", project="Xtracycle LongTail (open-source standard)"),
    I(code="cargo-flattrike", capability="trans-light-cargo", name="FlatTrike bolt-together cargo trike", description="Laser-cut flat-steel plates, tab-and-slot, bolted, no welding; ~148 kg cargo; TRL 3 (catalogue summary).",
      pathway="fabricate", bootstrap_level="B5-B6", evidence_maturity="E1-E2",
      validation={"built": A("Catalogue summary: prototype.", state="INFERRED")}, licence_class="share-alike", project="FlatTrike"),
    I(code="cargo-oho-trike", capability="trans-light-cargo", name="OHO Tricycle Cargo Bike", description="Open cargo tricycle documented to Open Know-How standards (catalogue summary).",
      pathway="fabricate", bootstrap_level="B4-B5", evidence_maturity="E1-E2",
      validation={"built": A("Catalogue summary.", state="INFERRED")}, licence_class="unknown", project="OHO Tricycle Cargo Bike"),
    I(code="cargo-upcycled-longjohn", capability="trans-light-cargo", name="Upcycled long-john cargo bike (parametric FreeCAD)", description="Attaches to an existing bicycle frame and fork (catalogue summary).",
      pathway="fabricate", bootstrap_level="B5", evidence_maturity="E1",
      validation={"built": A("Catalogue summary.", state="INFERRED")}, licence_class="unknown", project="pwnage101/cargo_bike"),
    I(code="drive-vesc", capability="trans-electric-drive-control", name="VESC open motor controller firmware", description="GPL-3.0 firmware for VESC DC/BLDC/FOC controllers, the base of many e-bikes and small EVs.",
      pathway="other", role="baseline", bootstrap_level="B6", evidence_maturity="E4",
      validation={"built_repeatedly": A("GPL-3.0 firmware supporting all VESC boards.", source="vesc-bldc-readme")}, licence_class="share-alike",
      project="VESC (vedderb/bldc)"),
    I(code="drive-ebics", capability="trans-electric-drive-control", name="EBiCS e-bike controller firmware", description="FOC firmware for Lishui hub-motor controllers (catalogue summary).",
      pathway="other", bootstrap_level="B6", evidence_maturity="E3",
      validation={"built_repeatedly": A("Catalogue summary.", state="INFERRED")}, licence_class="share-alike", project="EBiCS (EBiCS_Firmware)"),
    I(code="snow-used-snowmobile", capability="trans-snow-travel", name="Used snowmobile or ATV with tracks", description="Commodity. No source attached.",
      pathway="purchase", role="baseline", bootstrap_level="B7", evidence_maturity="E5",
      validation={"conventional_alternative": A("Conventional route.", state="INFERRED")}, licence_class="restricted"),
    I(code="snow-uaf-nanook-ev", capability="trans-snow-travel", name="UAF Nanook electric snowmobile design", description="Student competition design: 51.5 km range at 32 km/h under good snow (catalogue summary of the design paper).",
      pathway="experimental", bootstrap_level="B6", evidence_maturity="E1-E2",
      validation={"built": A("Catalogue summary of the design paper.", state="INFERRED")}, licence_class="unknown",
      project="UAF Nanook EV - Design of an affordable electric snowmobile"),
    I(code="trac-compact-excavator", capability="farm-traction-earthmoving", name="Used compact excavator (about 1 t)", description="Commodity machine for trenching, stumps and foundations. No source attached.",
      pathway="purchase", role="baseline", bootstrap_level="B7", evidence_maturity="E5",
      validation={"conventional_alternative": A("Conventional route.", state="INFERRED")}, licence_class="restricted", safety_critical=True),
    I(code="trac-used-tractor", capability="farm-traction-earthmoving", name="Used compact tractor with front loader", description="Commodity; used Soviet-era and Nordic tractors are common in the Baltics. No source attached.",
      pathway="recondition", bootstrap_level="B6-B7", evidence_maturity="E5",
      validation={"conventional_alternative": A("Conventional route.", state="INFERRED")}, licence_class="restricted", safety_critical=True),
    I(code="trac-ose-lifetrac", capability="farm-traction-earthmoving", name="OSE LifeTrac open tractor", description="Tracked or wheeled open tractor of steel tube driven by Power Cubes; first unit ~US$6,000, second prototype built in six days (2013); loader lift up to four tons.",
      pathway="fabricate", bootstrap_level="B4-B5", evidence_maturity="E3",
      validation={"built_repeatedly": A("Several prototypes; fourth iteration by 2013.", source="popsci-lifetrac-2013"),
                  "independently_reproduced": A("Replicated in Ghana in 2026; built repeatedly.", source="ose-gvcs-state-of-completion")},
      comparison={"capital": "under US$10,000 (OSE estimate) vs over US$40,000 for a comparable John Deere", "skills": "welding, hydraulics"},
      licence_class="share-alike", safety_critical=True, project="Open Source Ecology - Global Village Construction Set (GVCS)"),
    I(code="trac-nortracktor", capability="farm-traction-earthmoving", name="NorTrackTor (cold-climate LifeTrac IV, Yukon)", description="LifeTrac IV rebuilt for the Yukon: welded frame, lower centre of gravity, 2-inch axles with chain couplers; CAD$16,054 parts; OSE documentation spread across ~7 versions.",
      pathway="fabricate", bootstrap_level="B4-B5", evidence_maturity="E3",
      validation={"independently_reproduced": A("Independent cold-climate build from OSE LifeTrac IV.", source="yukon-nortracktor-2015"),
                  "failures_documented": A("Coupler shearing fixed with new hubs; front-heavy CoG corrected.", source="yukon-nortracktor-2015"),
                  "next_level_evidence": A("Season of field testing (planned for the following season in the report).", state="INFERRED")},
      comparison={"capital": "CAD$16,054 parts (2015)", "skills": "welding, hydraulics", "supply_chain_dependency": "hydraulic motors and valves"},
      licence_class="share-alike", safety_critical=True),
    I(code="pwr-ose-power-cube", capability="farm-shared-power-modules", name="OSE Power Cube hydraulic power unit", description="28 hp petrol engine driving a hydraulic pump, quick-connect mounts to move between machines (2013).",
      pathway="fabricate", role="baseline", bootstrap_level="B4-B5", evidence_maturity="E3",
      validation={"built_repeatedly": A("Built repeatedly.", source="ose-gvcs-state-of-completion"),
                  "measured_performance": A("28 hp; two cubes pull about two tons.", source="popsci-lifetrac-2013")},
      licence_class="share-alike", safety_critical=True, project="Open Source Ecology Power Cube"),
    I(code="pwr-ose-universal-rotor", capability="farm-shared-power-modules", name="OSE Universal Rotor", description="Common rotary drive intended to serve several GVCS machines; production library audit AUD07 asks whether one module can serve two real applications (catalogue: parked).",
      pathway="experimental", bootstrap_level="B4-B5", evidence_maturity="E0-E1",
      validation={"built": A("Catalogue summary: parked design.", state="INFERRED")}, licence_class="share-alike", project="Open Source Ecology Universal Rotor"),
    I(code="track-traccar", capability="trans-asset-tracking", name="Traccar self-hosted GPS tracking", description="Open-source tracking server supporting more than 2,000 tracker models (2024).",
      pathway="other", role="baseline", bootstrap_level="B6", evidence_maturity="E4",
      validation={"real_world_operation": A("Supports 2,000+ device models.", source="wikipedia-traccar")}, licence_class="open", project="Traccar"),
]
TR_NOT_MAPPED = {
    "Open-source 3D-printed tracked snowmobile (3Drcnc original + Ardupilot remix)": "model-scale RC vehicle, not a working snowmobile",
    "ITDP modern cycle rickshaw": "passenger rickshaw for hot-climate cities",
    "TABBY EVO (Open Motors / OSVehicle)": "no cold-climate record; road registration unclear",
    "OpenEV": "skateboard and scooter configurations; not farm transport",
    "Fleetbase / OpenBoxes / OpenLMIS": "logistics software for organisations",
}

write("health_safety.json", "Capability map: stay healthy and safe at home far from services (first aid, offline reference, tick-borne disease, smoke/CO alarms, radon). Medical devices deliberately not mapped.",
      HS_SOURCES, HS_NEED, HS_CAPS, HS_LINKS, HS_DEPS, HS_IMPLS, HS_NOT_MAPPED)
write("communications.json", "Capability map: stay connected, warned and informed in a rural home (backhaul, property network, off-grid mesh, EE-ALARM warnings, LoRaWAN, offline maps and knowledge).",
      CM_SOURCES, CM_NEED, CM_CAPS, CM_LINKS, CM_DEPS, CM_IMPLS, CM_NOT_MAPPED)
write("transport.json", "Capability map: transport, traction and shared farm power (road vehicles, cargo cycles, electric drive, snow travel, tractors and excavators, OSE Power Cube and Universal Rotor).",
      TR_SOURCES, TR_NEED, TR_CAPS, TR_LINKS, TR_DEPS, TR_IMPLS, TR_NOT_MAPPED)
