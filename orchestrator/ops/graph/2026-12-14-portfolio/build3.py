"""Three candidate capability maps (map portfolio, directive 2026-12-14,
section 5; development approved by the maintainer 2026-12-14):

    CM-AIR         Safe breathable air (Air and breathing)
    CM-HOMESAFETY  Household health and home safety (Personal safety and
                   protection); develops the candidate need record
                   household-health-and-home-safety
    CM-HEALTH      Access to essential health care (Physical and mental health)

    build3.py API [--post]

Built from canonical capabilities; seven new candidate capabilities where no
record holds the function. Every target is assumed from the need's threshold
or unknown with a bounded research task; none is claimed as evidenced.
CM-HEALTH covers access and household practice for physical and mental
health, prevention, medicines, and maternal, newborn and infant care, not
clinical provision: a clinical intervention or medical device needs
appropriate evidence, competent review and the applicable regulatory
compliance, and a technology shared with another map does not share its
acceptance requirements. Everything stays a candidate for the maintainer;
CM-HEALTH's approval also needs its independent review (medical category).
Dry run by default; --post sends one graph update and the research tasks."""
import json
import sys
import urllib.request

DAY = "2026-12-14"
BY = "Claude Code (claude-opus-5-5), map portfolio 2026-12-14"
WHY = "candidate maps of the map portfolio (directive 2026-12-14, section 5)"
JURISDICTION = "Where it is applied. The proving ground's is Estonia (EU): see its site profile."
HELD = f"held until the maintainer opens targeted research (map portfolio, {DAY})"
BOUNDARIES = ("Desk research: published guidelines, official guidance, standards summaries and "
              "manufacturer documentation; only the sections that answer the question; no whole "
              "standards; no personal health data; no site measurements or claims about a pilot "
              "site.")
CAP_KEEP = ("code", "name", "description", "purpose", "requires", "produces",
            "external_dependencies", "self_reproduction_fraction", "resilience", "failure_modes",
            "confidence", "uncertainties", "safety_critical")


def call(api, method, path, body=None):
    req = urllib.request.Request(api + path, method=method,
                                 data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read().decode())


def V(metric, unit, target=None, compare=">=", state="unknown", basis="", research="", note=""):
    return {"metric": metric, "unit": unit, "target": target, "compare": compare, "state": state,
            "basis": basis, "source": None, "locator": "", "research": research, "note": note}


def A(metric, basis, unit="pass", target=1.0, compare="="):
    """A pass/fail criterion assumed from the need's threshold."""
    return V(metric, unit, target, compare, "assumed", basis)


def U(question, research, significance):
    return {"question": question, "research": research, "significance": significance}


def level(outcome, demand, conditions, capacity, criteria, safety, verification, evidence,
          unknowns, acceptance, reliability=(), sources=()):
    return {"outcome": outcome, "demand": demand, "conditions": conditions,
            "capacity": list(capacity), "criteria": list(criteria),
            "reliability": list(reliability), "safety": safety, "verification": verification,
            "evidence": evidence, "unknowns": list(unknowns), "acceptance": acceptance,
            "jurisdiction": JURISDICTION, "basis": "ac-proposed", "sources": list(sources),
            "locator": "", "note": ""}


def cap(code, name, description, purpose, failure_modes, safety_critical, uncertainties=(),
        skills=(), knowledge=()):
    return {"code": code, "name": name, "description": description, "purpose": purpose,
            "requires": {"tools": [], "energy": [], "materials": [], "infrastructure": [],
                         "skills": list(skills), "knowledge": list(knowledge)},
            "produces": [], "external_dependencies": [], "self_reproduction_fraction": None,
            "resilience": {}, "failure_modes": list(failure_modes), "confidence": "medium",
            "uncertainties": list(uncertainties), "safety_critical": safety_critical,
            "routes": [], "bootstrap_level": None}


def node(key, capability, optional=False, note=""):
    return {"key": key, "capability": capability, "optional": optional, "note": note, "covers": {}}


def IF(capability, condition):
    return {"if": {"then": capability, "condition": condition}}


def rule(lv, label, *parts, note=""):
    return {"level": lv, "label": label, "expr": {"all": list(parts)}, "note": note}


# ------------------------------------------------------------ capabilities

NEW_CAPS = [
    cap("air-quality-assessment", "Find and measure indoor air hazards",
        "The home's air hazards identified and measured: smoke and carbon monoxide from cooking "
        "and heating, fine particles, damp and mould, radon from the ground, and dust, fumes or "
        "vapours from work done indoors. A walk-through names the sources; low-cost monitors for "
        "fine particles, carbon dioxide and humidity, and a long-term radon test, show where "
        "controls are needed and whether they work.",
        "Shows which air hazards a home has, so controls go where they are needed and can be "
        "checked.",
        ["Low-cost particle sensors read wrongly in high humidity or drift without checks "
         "against a reference.",
         "A short radon test taken in one season misrepresents the annual mean.",
         "A carbon dioxide reading is taken as a measure of pollutants it does not measure."],
        False, ["Accuracy of low-cost particle and carbon dioxide monitors for household use."]),
    cap("air-respiratory-protection", "Protect breathing during dusty, smoky or fume-producing work",
        "Respiratory protective equipment chosen for the hazard (wood and mineral dust, smoke, "
        "welding fume, mould spores, chemical vapour), fitted and fit-checked, worn for the task "
        "and replaced on schedule; used where source control and ventilation do not remove the "
        "hazard, never instead of them.",
        "Protects the lungs during the tasks that release hazardous dust, smoke or fumes.",
        ["A mask that does not seal on the face, or one rated for dust used against vapour.",
         "Filters used past their service life.",
         "Protective equipment used instead of extraction or ventilation."],
        True, ["Which tasks in a rural household and workshop need protection, and of what class."]),
    cap("safety-home-hazard-control", "Identify and control injury hazards at home",
        "Falls, burns and scalds, poisoning, drowning, electrical and tool injuries identified in "
        "a walk-through of the home, yard and working areas, and each controlled: medicines, "
        "chemicals and fuels stored out of children's reach in their original containers, stairs, "
        "steps and icy paths made safe, hot surfaces guarded, water containers and ponds made "
        "safe for small children, tools and machines guarded and stored.",
        "Prevents the common household injuries rather than treating them.",
        ["A walk-through done once and not repeated as children grow or uses change.",
         "Chemicals decanted into food or drink containers.",
         "Ice on paths and steps in winter."],
        True, ["The injury causes that matter most for rural households with children and "
               "older people."]),
    cap("safety-fire-response", "Put out small fires and escape from larger ones",
        "A fire blanket and extinguishers suited to the fires the home can have, placed by the "
        "kitchen, heater and workshop and serviced; an escape plan with two ways out of sleeping "
        "areas, practised by everyone in the household, and a meeting point outside; the rescue "
        "service called early.",
        "Stops small fires and gets everyone out of larger ones before help arrives.",
        ["An extinguisher of the wrong type, out of service or out of reach.",
         "An escape route blocked or a window that cannot be opened in winter.",
         "Fighting a fire too large to fight instead of leaving."],
        True, ["Extinguisher types and numbers for homes with solid-fuel heating and a workshop."]),
    cap("health-primary-care-access", "Register with and reach primary health care",
        "Every household member registered with a primary care provider, such as a family "
        "doctor or health centre, with the routes to it known and usable: appointments, a "
        "telephone advice line, teleconsultation where offered, and travel in all seasons. Each "
        "person's conditions, medicines and allergies are written down and kept privately at "
        "home for emergencies.",
        "Makes ordinary and urgent care reachable before it is needed.",
        ["A household member not registered, or registered with a practice out of reach.",
         "Advice lines and teleconsultation unusable without connectivity.",
         "No route to appointments in winter or for people who cannot drive."],
        False, ["Access times that count as adequate for rural households."]),
    cap("health-medicines-access", "Obtain and keep essential medicines safely",
        "Prescribed and over-the-counter medicines obtained lawfully from pharmacies, with "
        "supply kept through winter and travel disruption, stored as the label says "
        "(temperature, light, out of children's reach), and expired or unused medicines returned "
        "to a pharmacy. The household does not make or compound medicines.",
        "Keeps the medicines people depend on available and safe to use.",
        ["A chronic medicine running out when roads close or a pharmacy is out of stock.",
         "Medicines kept too warm, frozen or where children can reach them.",
         "Expired or another person's medicines used."],
        True, ["How large a supply buffer prescribers allow, and the storage limits of common "
               "medicines."]),
    cap("health-prevention-screening", "Keep vaccinations and screening up to date",
        "Each person's vaccinations follow the national schedule and any travel or "
        "occupational advice, with a record kept; adults take part in the screening programmes "
        "offered for their age and sex; children's development checks are attended.",
        "Prevents the diseases that vaccination and early detection prevent.",
        ["Doses missed or courses left incomplete after a move.",
         "Records lost, so nobody knows what is due.",
         "Screening invitations not reaching a rural address."],
        False, []),
    cap("health-maternal-infant-care", "Reach maternal, newborn and infant care",
        "Pregnancy registered early with a midwife or doctor and antenatal checks attended; "
        "birth planned in a facility or with a skilled attendant who can be reached in every "
        "season, with transport arranged; postnatal and newborn checks, feeding support and "
        "infant immunisations attended. The household arranges access; it does not provide "
        "clinical care.",
        "Gets mothers and babies the care that prevents most maternal and newborn deaths and "
        "harm.",
        ["Late booking or missed antenatal contacts.",
         "No transport to the birth facility in winter or at night.",
         "Danger signs in pregnancy or in the newborn not recognised in time."],
        True, ["Contact schedules and travel limits that count as adequate."]),
    cap("health-mental-health-support", "Reach mental health support",
        "Routes to help for distress, mental illness and substance use known and usable: "
        "primary care, crisis lines, community and peer support; isolation and seasonal low "
        "mood recognised; crisis contacts kept where everyone can find them.",
        "Gets people timely help for their mental health, including in a crisis.",
        ["Crisis contacts unknown or unreachable without connectivity.",
         "Isolation and stigma keep people from asking for help.",
         "Support out of reach of people who cannot travel."],
        True, ["Which routes work for remote households, and how quickly."]),
]

# Existing candidates whose one-line descriptions are made functional.
DESCRIBE = {
    "clean-cooking": (
        "Cooking with stoves and fuels that meet indoor air-quality targets.",
        "Cooking without harmful smoke or carbon monoxide: stoves and fuels whose emissions meet "
        "indoor air targets, a chimney or hood where they do not, and stoves used and maintained "
        "as designed."),
    "shel-indoor-air-cleaning": (
        "Removing smoke and fine particles from room air with filters and fans.",
        "Fine particles removed from room air by filtration sized to the room, for wildfire "
        "smoke and for indoor sources that source control and ventilation do not remove."),
}

# ------------------------------------------------------------ maps

AIR_SAFE = ("Combustion appliances, radon mitigation and respiratory protection are safety-critical: "
            "designs and installations follow the product's instructions and the applicable "
            "building and product rules, and gas or flue work is done by competent installers.")
AIR = {
    "need": {
        "code": "safe-breathable-air", "category": "Air and breathing",
        "name": "Breathe clean air at home and at work",
        "desired_state": "People breathe air at home and at work that does not harm them: no "
                         "smoke from cooking or heating in living spaces, damp and mould "
                         "controlled, radon kept low, and dust and fumes from work removed or "
                         "kept out of the lungs.",
        "minimum_threshold": "No smoke from cooking or heating in living spaces; a carbon monoxide "
                             "alarm wherever fuel is burned indoors; kitchens and bathrooms "
                             "ventilated so damp and odours clear; the home's air hazards named.",
        "baseline_threshold": "Radon measured in living spaces and kept below the reference level; "
                              "fine particles and carbon dioxide in living spaces within the "
                              "targets; smoke events and work dust controlled at source, by "
                              "filtration or by respiratory protection.",
        "improved_threshold": "Indoor fine particles near the long-term health guideline all year; "
                              "air quality monitored continuously in living spaces, with controls "
                              "adjusted from the readings.",
        "improvements": ["continuous monitoring with alerts", "heat-recovery ventilation"],
        "baseline_status": "unknown",
        "baseline_note": "AC-proposed planning thresholds (map portfolio, 2026-12-14); every "
                         "numeric target is unknown and held for research (CM-AIR AIR-R1, "
                         "AIR-R2).",
    },
    "map": {
        "key": "CM-AIR", "family": "physical",
        "primary": "Air and breathing",
        "also_serves": ["Physical and mental health", "Shelter and thermal comfort"],
        "boundary": "Indoor air in homes and workspaces: combustion smoke and carbon monoxide, "
                    "fine particles, damp and mould, radon, and dust, fumes and vapours from "
                    "work. Heating performance and the building envelope are CM-THERMAL, fire "
                    "response CM-HOMESAFETY, outdoor environmental quality a recorded gap.",
        "users": "Every household member, with particular care for children, older people and "
                 "people with heart or lung disease; people working in workshops.",
        "geography": "Any household or small community; written for temperate and cold climates "
                     "with long heating seasons, when windows stay shut. A place's conditions "
                     "come from its site profile.",
        "assumptions": ["Cooking and heating may burn solid fuel.",
                        "Low-cost monitors are checked against a reference before their "
                        "readings decide anything."],
        "metrics": ["24-hour and annual indoor fine particles (PM2.5)", "carbon monoxide",
                    "carbon dioxide as a ventilation indicator", "relative humidity",
                    "annual mean radon"],
        "nodes": [
            node("AIR01", "air-quality-assessment"),
            node("AIR02", "clean-cooking"),
            node("AIR03", "shel-ventilation-moisture", note="Shared with CM-THERMAL H04."),
            node("AIR04", "safety-fire-co-alarms", True,
                 "Where fuel is burned indoors; shared with CM-HOMESAFETY."),
            node("AIR05", "safety-radon", note="Required from the baseline level."),
            node("AIR06", "shel-indoor-air-cleaning", True),
            node("AIR07", "air-respiratory-protection", True),
        ],
        "rules": [
            rule("minimum", "smoke-free living spaces, carbon monoxide detected, damp cleared",
                 "air-quality-assessment", "clean-cooking", "shel-ventilation-moisture",
                 IF("safety-fire-co-alarms", "fuel is burned indoors")),
            rule("baseline", "radon low; particles and ventilation within targets",
                 "air-quality-assessment", "clean-cooking", "shel-ventilation-moisture",
                 IF("safety-fire-co-alarms", "fuel is burned indoors"), "safety-radon",
                 IF("shel-indoor-air-cleaning",
                    "smoke events or indoor particle sources are not controlled at source"),
                 IF("air-respiratory-protection", "dusty, smoky or fume-producing work is done")),
            rule("improved", "near-guideline particles all year, monitored",
                 "air-quality-assessment", "clean-cooking", "shel-ventilation-moisture",
                 IF("safety-fire-co-alarms", "fuel is burned indoors"), "safety-radon",
                 IF("shel-indoor-air-cleaning",
                    "smoke events or indoor particle sources are not controlled at source"),
                 IF("air-respiratory-protection", "dusty, smoky or fume-producing work is done")),
        ],
        "thresholds": {
            "minimum": level(
                "No smoke from cooking or heating in living spaces; carbon monoxide detected "
                "wherever fuel is burned indoors; damp and odours cleared from kitchens and "
                "bathrooms; the home's air hazards named.",
                "Every occupied room, through the heating season.",
                "Windows shut in the heating season; normal cooking and heating.",
                [A("occupied rooms walked through for air hazards", "the need's minimum threshold")],
                [A("no visible smoke or smoke smell in living spaces during cooking and heating",
                   "the need's minimum threshold"),
                 A("a working carbon monoxide alarm in each room where fuel is burned",
                   "the need's minimum threshold"),
                 V("24-hour mean indoor PM2.5 in living spaces", "ug/m3", None, "<=",
                   research="map:CM-AIR:AIR-R1")],
                AIR_SAFE,
                "Walk-through record; alarm test; a 24-hour particle reading in the main living "
                "space during cooking and heating.",
                "Walk-through record and monitor readings, kept by the household.",
                [U("Indoor particle and carbon monoxide targets for homes, and emission targets "
                   "for household stoves", "map:CM-AIR:AIR-R1", "sets the criteria")],
                "Walk through the home, test the alarms and read a monitor over 24 hours of "
                "ordinary cooking and heating."),
            "baseline": level(
                "Radon in living spaces below the reference level; fine particles and carbon "
                "dioxide within the targets; smoke events and work dust controlled.",
                "Every occupied room and indoor workspace, all year.",
                "A full heating season, and any smoke event.",
                [A("living spaces with a long-term radon measurement", "the need's baseline "
                   "threshold")],
                [V("annual mean indoor radon in living spaces", "Bq/m3", None, "<=",
                   research="map:CM-AIR:AIR-R2"),
                 V("24-hour mean indoor PM2.5 in living spaces", "ug/m3", None, "<=",
                   research="map:CM-AIR:AIR-R1"),
                 V("carbon dioxide in occupied bedrooms overnight", "ppm", None, "<=",
                   research="map:CM-AIR:AIR-R1")],
                AIR_SAFE,
                "Long-term radon test results; a week of particle and carbon dioxide readings in "
                "the heating season.",
                "Radon test report and monitor logs.",
                [U("Radon reference level and measurement protocol", "map:CM-AIR:AIR-R2",
                   "sets the radon criterion"),
                 U("Indoor particle and ventilation targets", "map:CM-AIR:AIR-R1",
                   "sets the particle and carbon dioxide criteria")],
                "Read the radon report and a heating-season week of monitor logs against the "
                "targets."),
            "improved": level(
                "Indoor fine particles near the long-term health guideline all year, with "
                "continuous monitoring and controls adjusted from the readings.",
                "Every occupied room, all year.",
                "All seasons, including smoke events.",
                [A("living spaces monitored continuously", "the need's improved threshold")],
                [V("annual mean indoor PM2.5 in living spaces", "ug/m3", None, "<=",
                   research="map:CM-AIR:AIR-R1")],
                AIR_SAFE,
                "A year of monitor data from the living spaces.",
                "Annual monitor summary.",
                [U("Long-term indoor particle target", "map:CM-AIR:AIR-R1",
                   "sets the improved criterion")],
                "Review a year of monitor data against the target."),
        },
        "bootstrap": ["Walk through the home and name the air hazards.",
                      "Fit carbon monoxide alarms where fuel is burned.",
                      "Measure radon over the heating season.",
                      "Fix smoke at source before filtering it."],
        "external_dependencies": ["certified alarms and radon test kits",
                                  "competent installers for flues and radon mitigation"],
        "bottlenecks": ["radon results take months", "monitor accuracy"],
        "candidate_packs": [],
        "validation_plan": ["Heating-season monitor logs before and after each control."],
        "safety_boundary": AIR_SAFE,
        "value": "",
        "library": [],
        "sources": ["who-dampness-mould-2009", "@https://www.who.int/news-room/fact-sheets/detail/household-a",
                    "@https://www.who.int/health-topics/radon", "ssm-nordic-radon-2024",
                    "ucdavis-diy-air-cleaners-2021"],
        "sets": {},
    },
}

HOME_SAFE = ("First aid within training only; alarms and extinguishers certified to the "
             "applicable product rules; tick-borne disease vaccination follows national advice "
             "and a clinician. No clinical treatment beyond first aid.")
HOME = {
    "need": {
        "code": "household-health-and-home-safety", "category": "Personal safety and protection",
        "name": "Stay healthy and safe at home far from services",
        "desired_state": "A household far from services can give effective first aid, prevent "
                         "the common injuries and household hazards, detect and escape fire and "
                         "carbon monoxide, prevent tick-borne disease where ticks are present, "
                         "and reach help.",
        "minimum_threshold": "At least one adult trained in first aid to current guidelines and "
                             "a stocked first aid kit; working smoke alarms on every level and a "
                             "carbon monoxide alarm wherever fuel is burned; the emergency number "
                             "reachable from the home; the main injury hazards identified and "
                             "controlled.",
        "baseline_threshold": "Two or more trained adults; a fire blanket and extinguishers, and "
                              "an escape plan everyone has practised; alarms tested monthly and "
                              "replaced at the end of their service life; tick-bite prevention "
                              "where ticks are present, with vaccination where a vaccine is "
                              "recommended against the local disease.",
        "improved_threshold": "Remote or wilderness first aid skills, a winter evacuation and "
                              "contact plan, and neighbours trained as a mutual-aid group.",
        "improvements": ["remote and wilderness first aid",
                         "telemedicine access (needs reliable connectivity and a device)",
                         "community first responders"],
        "baseline_status": "partial",
        "baseline_note": "Thresholds compiled by the assistant from IFRC first aid guidance and "
                         "the earlier record (revised 2026-12-10 after the independent graph "
                         "review); radon moved to CM-AIR and national rules to each level's "
                         "jurisdiction (map portfolio, 2026-12-14). The maintainer should "
                         "confirm them.",
    },
    "map": {
        "key": "CM-HOMESAFETY", "family": "service",
        "primary": "Personal safety and protection",
        "also_serves": ["Physical and mental health"],
        "boundary": "Injury prevention, first aid, fire and carbon monoxide detection, fire "
                    "response and escape, tick-borne disease prevention, and reaching emergency "
                    "help, by the household. Health care access is CM-HEALTH, indoor air "
                    "CM-AIR, disruption of essential services CM-CONTINUITY.",
        "users": "Every household member; trained adults give first aid.",
        "geography": "Any household or small community far from emergency services; written for "
                     "temperate and cold climates. A place's conditions come from its site "
                     "profile.",
        "assumptions": ["Emergency services may take a long time to arrive.",
                        "First aid stays within the training each person holds."],
        "metrics": ["trained adults", "alarm tests", "escape drills", "injuries",
                    "tick-borne disease cases"],
        "nodes": [
            node("HS01", "safety-home-hazard-control"),
            node("HS02", "health-first-aid"),
            node("HS03", "safety-fire-co-alarms"),
            node("HS04", "comms-emergency-calling", note="Shared with CM-COMMS CO08."),
            node("HS05", "safety-fire-response", note="Required from the baseline level."),
            node("HS06", "health-tick-borne-disease-prevention", True),
        ],
        "rules": [
            rule("minimum", "first aid, alarms, emergency calling, hazards controlled",
                 "safety-home-hazard-control", "health-first-aid", "safety-fire-co-alarms",
                 "comms-emergency-calling"),
            rule("baseline", "fire response and tick-borne disease prevention",
                 "safety-home-hazard-control", "health-first-aid", "safety-fire-co-alarms",
                 "comms-emergency-calling", "safety-fire-response",
                 IF("health-tick-borne-disease-prevention", "ticks are present in the area")),
            rule("improved", "remote first aid and mutual aid",
                 "safety-home-hazard-control", "health-first-aid", "safety-fire-co-alarms",
                 "comms-emergency-calling", "safety-fire-response",
                 IF("health-tick-borne-disease-prevention", "ticks are present in the area")),
        ],
        "thresholds": {
            "minimum": level(
                "At least one trained adult and a stocked kit; smoke and carbon monoxide alarms "
                "working; the emergency number reachable; the main injury hazards controlled.",
                "The household and anyone staying with it.",
                "Any time of day or year.",
                [V("adults trained in first aid", "people", 1, ">=", "assumed",
                   "the need's minimum threshold")],
                [A("a working smoke alarm on every level", "the need's minimum threshold"),
                 A("a working carbon monoxide alarm in each room where fuel is burned",
                   "the need's minimum threshold"),
                 A("a first aid kit stocked and in date", "the need's minimum threshold"),
                 A("the main injury hazards from the walk-through controlled",
                   "the need's minimum threshold")],
                HOME_SAFE,
                "Training certificates; alarm test; kit check; hazard walk-through record.",
                "Certificates and records kept by the household.",
                [U("First aid training refresh interval and kit contents for remote households",
                   "map:CM-HOMESAFETY:HS-R2", "sets the training and kit criteria")],
                "Check certificates, test the alarms, check the kit and walk through the "
                "hazards."),
            "baseline": level(
                "Two or more trained adults; fire response equipment and a practised escape "
                "plan; alarms tested and replaced on schedule; tick-borne disease prevented "
                "where ticks are present.",
                "The household and anyone staying with it.",
                "Any time of day or year, including winter nights.",
                [V("adults trained in first aid", "people", 2, ">=", "assumed",
                   "the need's baseline threshold")],
                [A("alarms tested monthly and replaced at the end of their service life",
                   "the need's baseline threshold"),
                 V("escape drills practised by the whole household", "per year", None, ">=",
                   research="map:CM-HOMESAFETY:HS-R1"),
                 V("extinguishers by fire class and location", "pass", None, "=",
                   research="map:CM-HOMESAFETY:HS-R1")],
                HOME_SAFE,
                "Alarm test log; drill record; extinguisher service labels; vaccination "
                "records kept privately.",
                "Logs and labels kept by the household.",
                [U("Extinguisher selection, escape plans and drill frequency for homes with "
                   "solid-fuel heating", "map:CM-HOMESAFETY:HS-R1", "sets the fire criteria")],
                "Read the logs, run a drill and check the extinguishers."),
            "improved": level(
                "Remote first aid skills, a winter evacuation and contact plan, and a trained "
                "mutual-aid group of neighbours.",
                "The household and its neighbours.",
                "Long waits for emergency services, including in winter.",
                [V("neighbouring households in the mutual-aid group", "households", None, ">=",
                   research="map:CM-HOMESAFETY:HS-R2")],
                [A("a written winter evacuation and contact plan", "the need's improved threshold"),
                 A("at least one adult with remote or wilderness first aid training",
                   "the need's improved threshold")],
                HOME_SAFE,
                "Plan and certificates; mutual-aid contact list.",
                "Plan and certificates kept by the household.",
                [U("Size and training of a useful mutual-aid group", "map:CM-HOMESAFETY:HS-R2",
                   "sets the improved capacity")],
                "Review the plan and the group's training."),
        },
        "bootstrap": ["Walk through the home for hazards.", "Fit and test alarms.",
                      "Train one adult in first aid.", "Write and practise the escape plan."],
        "external_dependencies": ["first aid training providers", "certified alarms and "
                                  "extinguishers", "vaccination services"],
        "bottlenecks": ["training availability in rural areas"],
        "candidate_packs": [],
        "validation_plan": ["Annual drill and kit check."],
        "safety_boundary": HOME_SAFE,
        "value": "",
        "library": [],
        "sources": ["ifrc-first-aid-guidelines-2020",
                    "@https://www.ifrc.org/sites/default/files/2026-03/",
                    "@https://www.nfpa.org/education-and-research/research/nfpa-re",
                    "@https://www.cdc.gov/ticks/prevention/index.html",
                    "@https://www.who.int/publications/i/item/who-wer-8624-241-256"],
        "sets": {},
    },
}

HEALTH_SAFE = ("Access and household practice only. Diagnosis, treatment, prescribing, "
               "compounding, clinical procedures and medical devices are for licensed "
               "professionals and products: a clinical intervention or device named here needs "
               "appropriate evidence, competent review and the applicable regulatory compliance, "
               "and sharing a technology with another map does not share its acceptance "
               "requirements. Personal health data never enters public records or the research "
               "pipeline.")
HEALTH = {
    "need": {
        "code": "essential-health-care-access", "category": "Physical and mental health",
        "name": "Reach essential health care for body and mind",
        "desired_state": "Everyone in the household can reach primary, urgent and emergency care, "
                         "mental health support, essential medicines, prevention, and maternal, "
                         "newborn and infant care when they need it, in every season.",
        "minimum_threshold": "Everyone registered with a primary care provider; the emergency "
                             "number reachable; essential medicines obtained and stored safely; "
                             "crisis contacts for mental health known.",
        "baseline_threshold": "Vaccinations and screening up to date; maternal, newborn and "
                              "infant care reachable whenever a pregnancy or infant is in the "
                              "household; medicines kept through disruption; care reachable by "
                              "people who cannot travel by their own means.",
        "improved_threshold": "Teleconsultation usable from home; continuity of care with a known "
                              "clinician; health needs reviewed each year.",
        "improvements": ["teleconsultation", "community health worker or nurse visits"],
        "baseline_status": "unknown",
        "baseline_note": "AC-proposed planning thresholds (map portfolio, 2026-12-14): access "
                         "conditions, not clinical outcomes. Access times and supply buffers are "
                         "unknown and held for research (CM-HEALTH HC-R1, HC-R2, HC-R3).",
    },
    "map": {
        "key": "CM-HEALTH", "family": "service",
        "primary": "Physical and mental health",
        "also_serves": ["Personal safety and protection", "Mobility and independence"],
        "boundary": "Access to health care and household health practice: primary, urgent and "
                    "emergency care, mental health support, prevention, essential medicines, "
                    "and maternal, newborn and infant care. Not clinical provision. First aid "
                    "and home injury prevention are CM-HOMESAFETY, practical care support "
                    "CM-CARE.",
        "users": "Every household member; pregnant women, infants, older people and people with "
                 "chronic or mental health conditions first.",
        "geography": "Any household or small community far from health services; written for "
                     "temperate and cold climates. A place's services come from its site "
                     "profile.",
        "assumptions": ["A public or insured health system exists; the map does not replace it.",
                        "Health records stay private to each person."],
        "metrics": ["registration", "travel time to primary and emergency care",
                    "medicine supply days", "vaccination and screening status",
                    "antenatal and postnatal contacts"],
        "nodes": [
            node("HC01", "health-primary-care-access"),
            node("HC02", "comms-emergency-calling", note="Shared with CM-COMMS and CM-HOMESAFETY."),
            node("HC03", "health-medicines-access"),
            node("HC04", "health-mental-health-support"),
            node("HC05", "health-prevention-screening", note="Required from the baseline level."),
            node("HC06", "health-maternal-infant-care", True),
            node("HC07", "store-cold-chain-monitoring", True,
                 "Medicines or vaccines that need refrigeration at home; shared with CM-PRESERVE."),
            node("HC08", "care-service-access-transport", True, "Shared with CM-CARE."),
        ],
        "rules": [
            rule("minimum", "registered, emergency calling, medicines, crisis contacts",
                 "health-primary-care-access", "comms-emergency-calling",
                 "health-medicines-access", "health-mental-health-support"),
            rule("baseline", "prevention, maternal and infant care, care reachable for all",
                 "health-primary-care-access", "comms-emergency-calling",
                 "health-medicines-access", "health-mental-health-support",
                 "health-prevention-screening",
                 IF("health-maternal-infant-care", "a pregnancy or an infant is in the household"),
                 IF("store-cold-chain-monitoring",
                    "medicines or vaccines that need refrigeration are kept at home"),
                 IF("care-service-access-transport",
                    "someone cannot reach care by their own means")),
            rule("improved", "teleconsultation and continuity",
                 "health-primary-care-access", "comms-emergency-calling",
                 "health-medicines-access", "health-mental-health-support",
                 "health-prevention-screening",
                 IF("health-maternal-infant-care", "a pregnancy or an infant is in the household"),
                 IF("store-cold-chain-monitoring",
                    "medicines or vaccines that need refrigeration are kept at home"),
                 IF("care-service-access-transport",
                    "someone cannot reach care by their own means")),
        ],
        "thresholds": {
            "minimum": level(
                "Everyone registered with primary care; emergency care reachable; essential "
                "medicines obtained and stored safely; mental health crisis contacts known.",
                "Every household member.",
                "All seasons, day and night.",
                [A("household members registered with a primary care provider",
                   "the need's minimum threshold")],
                [V("travel time to urgent or emergency care", "min", None, "<=",
                   research="map:CM-HEALTH:HC-R1"),
                 A("each person's conditions, medicines and allergies written down at home",
                   "the need's minimum threshold"),
                 A("crisis contacts for mental health kept where everyone can find them",
                   "the need's minimum threshold")],
                HEALTH_SAFE,
                "Registration confirmed; emergency route known; medicine storage checked.",
                "The household's own private records.",
                [U("Access times to primary, urgent and emergency care that count as adequate",
                   "map:CM-HEALTH:HC-R1", "sets the access criteria")],
                "Confirm registration and routes with each person, privately."),
            "baseline": level(
                "Prevention up to date; maternal, newborn and infant care reachable; medicines "
                "kept through disruption; care reachable by everyone.",
                "Every household member, including pregnant women and infants.",
                "All seasons, including winter closures.",
                [V("supply of each chronic medicine held at home", "days", None, ">=",
                   research="map:CM-HEALTH:HC-R2")],
                [A("vaccinations follow the national schedule for each person",
                   "the need's baseline threshold"),
                 V("antenatal care contacts in a pregnancy", "contacts", None, ">=",
                   research="map:CM-HEALTH:HC-R3"),
                 V("travel time to the planned birth facility", "min", None, "<=",
                   research="map:CM-HEALTH:HC-R3")],
                HEALTH_SAFE,
                "Vaccination records; medicine stock check; birth and transport plan when "
                "relevant.",
                "Private records kept by each person.",
                [U("Supply buffers and home storage of medicines", "map:CM-HEALTH:HC-R2",
                   "sets the medicine criteria"),
                 U("Maternal, newborn and infant care contacts and travel limits",
                   "map:CM-HEALTH:HC-R3", "sets the maternal criteria")],
                "Review records and plans with each person, privately."),
            "improved": level(
                "Teleconsultation usable from home; continuity with a known clinician; health "
                "needs reviewed each year.",
                "Every household member.",
                "All seasons.",
                [A("household members with a named primary care clinician",
                   "the need's improved threshold")],
                [A("a teleconsultation completed from home in the last year where offered",
                   "the need's improved threshold"),
                 A("each person's health needs reviewed in the last year",
                   "the need's improved threshold")],
                HEALTH_SAFE,
                "Appointment and review records.",
                "Private records kept by each person.",
                [U("Access times to primary care", "map:CM-HEALTH:HC-R1",
                   "bounds what counts as continuity")],
                "Review with each person, privately."),
        },
        "bootstrap": ["Register everyone with primary care.",
                      "Write down each person's conditions, medicines and allergies.",
                      "Learn the emergency and crisis routes.",
                      "Plan winter supply of medicines."],
        "external_dependencies": ["primary care, emergency and maternity services",
                                  "pharmacies", "vaccination services"],
        "bottlenecks": ["distance and winter travel", "connectivity for teleconsultation"],
        "candidate_packs": [],
        "validation_plan": ["Annual private review of access with each person."],
        "safety_boundary": HEALTH_SAFE,
        "value": "",
        "library": [],
        "sources": ["@https://www.who.int/health-topics/emergency-care",
                    "@https://www.who.int/docs/default-source/medicines/norms-and-",
                    "hesperian-wtnd-2025", "wikimed-app", "who-cbr-2010"],
        "sets": {},
    },
}

MAPS = [AIR, HOME, HEALTH]

# Links: (capability, category, need, relevance, note).
LINKS = [
    ("air-quality-assessment", "Air and breathing", "safe-breathable-air", "required", "CM-AIR AIR01"),
    ("clean-cooking", "Air and breathing", "safe-breathable-air", "required", "CM-AIR AIR02"),
    ("shel-ventilation-moisture", "Air and breathing", "safe-breathable-air", "required", "CM-AIR AIR03"),
    ("safety-fire-co-alarms", "Air and breathing", "safe-breathable-air", "required", "CM-AIR AIR04"),
    ("safety-radon", "Air and breathing", "safe-breathable-air", "required", "CM-AIR AIR05"),
    ("shel-indoor-air-cleaning", "Air and breathing", "safe-breathable-air", "required", "CM-AIR AIR06"),
    ("air-respiratory-protection", "Air and breathing", "safe-breathable-air", "required", "CM-AIR AIR07"),
    ("safety-home-hazard-control", "Personal safety and protection",
     "household-health-and-home-safety", "required", "CM-HOMESAFETY HS01"),
    ("health-first-aid", "Personal safety and protection", "household-health-and-home-safety",
     "required", "CM-HOMESAFETY HS02"),
    ("safety-fire-co-alarms", "Personal safety and protection", "household-health-and-home-safety",
     "required", "CM-HOMESAFETY HS03"),
    ("comms-emergency-calling", "Personal safety and protection",
     "household-health-and-home-safety", "required", "CM-HOMESAFETY HS04"),
    ("safety-fire-response", "Personal safety and protection", "household-health-and-home-safety",
     "required", "CM-HOMESAFETY HS05"),
    ("health-tick-borne-disease-prevention", "Personal safety and protection",
     "household-health-and-home-safety", "required", "CM-HOMESAFETY HS06"),
    ("health-primary-care-access", "Physical and mental health", "essential-health-care-access",
     "required", "CM-HEALTH HC01"),
    ("comms-emergency-calling", "Physical and mental health", "essential-health-care-access",
     "required", "CM-HEALTH HC02"),
    ("health-medicines-access", "Physical and mental health", "essential-health-care-access",
     "required", "CM-HEALTH HC03"),
    ("health-mental-health-support", "Physical and mental health", "essential-health-care-access",
     "required", "CM-HEALTH HC04"),
    ("health-prevention-screening", "Physical and mental health", "essential-health-care-access",
     "required", "CM-HEALTH HC05"),
    ("health-maternal-infant-care", "Physical and mental health", "essential-health-care-access",
     "required", "CM-HEALTH HC06"),
    ("store-cold-chain-monitoring", "Physical and mental health", "essential-health-care-access",
     "supporting", "CM-HEALTH HC07"),
    ("care-service-access-transport", "Physical and mental health",
     "essential-health-care-access", "supporting", "CM-HEALTH HC08"),
]


def task(key, map_key, node_keys, title, question, decision, evidence, inputs, stop):
    return {"key": key, "kind": "capability-gap", "subject": "", "title": title, "priority": 3,
            "detail": {"map": map_key, "node": node_keys, "held": HELD, "active": False,
                       "stage": "map portfolio", "question": question, "decision": decision,
                       "evidence": evidence, "inputs": inputs, "reuses": [],
                       "boundaries": BOUNDARIES,
                       "deliverable": "A table of targets with sources and states; no personal "
                                      "data.",
                       "acceptance": "Targets cited with locators, or left unknown.",
                       "stop_condition": stop, "next_action": "Held for the maintainer.",
                       "reviewer": "maintainer", "opened_by": BY, "depends_on": []}}


TASKS = [
    task("map:CM-AIR:AIR-R1", "CM-AIR", "AIR01, AIR02, AIR03, AIR06",
         "Indoor particle, carbon monoxide and ventilation targets for homes",
         "Which 24-hour and annual indoor PM2.5 targets, carbon monoxide limits, household stove "
         "emission rates and bedroom carbon dioxide levels should a home meet at each level.",
         "The particle, carbon monoxide and ventilation criteria of CM-AIR's three levels.",
         "WHO global air quality guidelines (2021) and indoor air quality guidelines for "
         "household fuel combustion (2014) with their tables cited; a ventilation standard's "
         "occupied-room category values (EN 16798-1 or equivalent) where available; each value "
         "with its averaging time.",
         "WHO household air pollution fact sheet; WHO dampness and mould guidelines (2009); "
         "UC Davis DIY air cleaner case study.",
         "Stop when WHO and one ventilation standard give each value, or the sources reviewed "
         "give none."),
    task("map:CM-AIR:AIR-R2", "CM-AIR", "AIR05",
         "Radon reference level and measurement protocol for homes",
         "Which annual mean radon reference level applies in living spaces, and how long and "
         "where must a measurement run to compare with it.",
         "The radon criterion of CM-AIR's baseline and improved levels.",
         "WHO handbook on indoor radon (2009) reference level with its section cited; the "
         "European Basic Safety Standards Directive 2013/59/Euratom upper limit for national "
         "reference levels; the national reference level and test protocol where the map is "
         "applied.",
         "WHO radon health topic; Nordic radon management overview (SSM 2024:01).",
         "Stop when the WHO level, the EU upper limit and the national level and protocol are "
         "cited, or shown not to exist."),
    task("map:CM-HOMESAFETY:HS-R1", "CM-HOMESAFETY", "HS03, HS05",
         "Fire extinguishers, escape plans and drills for homes with solid-fuel heating",
         "Which extinguisher types and numbers, fire blanket and placement suit a home with "
         "solid-fuel heating, a kitchen and a workshop, and how often should the household "
         "practise its escape plan.",
         "The fire response criteria of CM-HOMESAFETY's baseline level.",
         "Fire service or fire protection association home fire safety guidance naming "
         "extinguisher classes and drill frequency, cited with section; product standard "
         "classes (EN 3 or equivalent) for the types named.",
         "NFPA smoke alarm research; the existing alarm records.",
         "Stop when one fire authority's home guidance gives types, placement and drill "
         "frequency, or none does."),
    task("map:CM-HOMESAFETY:HS-R2", "CM-HOMESAFETY", "HS02",
         "First aid training refresh, kit contents and mutual-aid groups for remote households",
         "How often should household first aiders refresh their training, what should a remote "
         "household's kit hold, and how large a trained mutual-aid group makes a difference to "
         "response times.",
         "The training, kit and mutual-aid criteria of CM-HOMESAFETY's three levels.",
         "IFRC International First Aid, Resuscitation and Education Guidelines 2025 sections on "
         "training retention and kits; a wilderness or remote first aid curriculum's kit list; "
         "community first responder programme evaluations.",
         "IFRC guidelines 2020 and 2025; OSHA first aid kit appendix.",
         "Stop when IFRC and one remote first aid curriculum give each value, or none does."),
    task("map:CM-HEALTH:HC-R1", "CM-HEALTH", "HC01, HC02",
         "Access times to primary, urgent and emergency care for rural households",
         "Which travel or response times to primary care, urgent care and emergency care count "
         "as adequate for rural households, and how are they measured.",
         "The access criteria of CM-HEALTH's minimum and improved levels.",
         "WHO or EU health system access indicators and emergency medical service response "
         "time standards, cited with section; the national primary care registration and "
         "access rules where the map is applied.",
         "WHO emergency care health topic; national teleconsultation guidance.",
         "Stop when one international and one national source give each value, or none does."),
    task("map:CM-HEALTH:HC-R2", "CM-HEALTH", "HC03, HC07",
         "Medicine supply buffers and home storage",
         "How many days of a chronic medicine may a household hold, and what storage limits "
         "(temperature, light, refrigeration) apply to common medicines and vaccines kept at "
         "home.",
         "The medicine criteria of CM-HEALTH's baseline level.",
         "National prescription and dispensing rules on quantities; WHO TRS 961 Annex 9 for "
         "time- and temperature-sensitive products, cited with section; pharmacy guidance on "
         "home storage and return of medicines.",
         "WHO TRS 961 Annex 9; national vaccine storage guidelines.",
         "Stop when the national dispensing limits and WHO storage guidance are cited, or none "
         "is found."),
    task("map:CM-HEALTH:HC-R3", "CM-HEALTH", "HC06",
         "Maternal, newborn and infant care contacts and travel limits",
         "How many antenatal and postnatal contacts, which newborn checks, and what travel "
         "time to a birth facility count as adequate.",
         "The maternal and infant criteria of CM-HEALTH's baseline level.",
         "WHO recommendations on antenatal care for a positive pregnancy experience (2016) and "
         "on maternal and newborn postnatal care (2022), cited with recommendation numbers; "
         "national maternity care guidance where the map is applied.",
         "WHO emergency care health topic; Where There Is No Doctor (Hesperian) for danger "
         "signs.",
         "Stop when WHO and national guidance give each value, or none does."),
]


def resolve_sources(api: str, problems: list[str]) -> None:
    keys = [s["key"] for s in call(api, "GET", "/graph/sources")
            if not (s.get("bibliographic") or {}).get("alias_of")]
    for m in MAPS:
        out = []
        for k in m["map"]["sources"]:
            if k.startswith("@"):
                hit = [x for x in keys if x.startswith(k[1:])]
                if len(hit) != 1:
                    problems.append(f"{m['map']['key']}: source prefix {k[1:]!r} matches {len(hit)}")
                    continue
                out.append(hit[0])
            elif k in keys:
                out.append(k)
            else:
                problems.append(f"{m['map']['key']}: no source {k!r}")
        m["map"]["sources"] = out


def payload(api: str) -> tuple[dict, list[str]]:
    problems: list[str] = []
    resolve_sources(api, problems)
    g = call(api, "GET", "/graph/export?candidates=true")
    caps = {c["code"]: c for c in g["capabilities"]}
    needs = {n["code"]: n for n in g["needs"]}
    for c in NEW_CAPS:
        if c["code"] in caps:
            problems.append(f"capability {c['code']} exists")
    rows = list(NEW_CAPS)
    for code, (old, new) in DESCRIBE.items():
        c = caps.get(code)
        if c is None or c["status"] != "candidate" or c["description"] != old:
            problems.append(f"{code}: not the candidate as written")
            continue
        rec = {k: c.get(k) for k in CAP_KEEP}
        rec["routes"] = [{k: v for k, v in r.items() if v not in (None, "") or k == "name"}
                         for r in c.get("routes") or []]
        rec["bootstrap_level"] = c.get("bootstrap") or None
        rec["description"] = new
        rows.append(rec)
    known = set(caps) | {c["code"] for c in NEW_CAPS}
    need_rows = []
    for m in MAPS:
        n, mp = dict(m["need"]), m["map"]
        old = needs.get(n["code"])
        if n["code"] == "household-health-and-home-safety":
            if old is None or old["status"] != "candidate" or old.get("map"):
                problems.append("household-health-and-home-safety is not the candidate without a map")
        elif old is not None:
            problems.append(f"need {n['code']} exists")
        if any(x.get("key") == mp["key"] for x in (o.get("map") or {} for o in g["needs"])):
            problems.append(f"map {mp['key']} exists")
        for x in mp["nodes"]:
            if x["capability"] not in known:
                problems.append(f"{mp['key']} {x['key']}: no capability {x['capability']}")
        n["map"] = mp
        need_rows.append(n)
    links = [{"capability": c, "category": cat, "need": need, "relevance": rel, "note": note,
              "state": "INFERRED", "source": None, "locator": ""} for c, cat, need, rel, note in LINKS]
    update = {"origin": "maintainer", "proposed_by": BY, "summary": WHY,
              "capabilities": rows, "links": links, "needs": need_rows}
    return update, problems


def main(argv):
    api = argv[1].rstrip("/")
    update, problems = payload(api)
    print("capabilities", len(update["capabilities"]), "links", len(update["links"]),
          "needs", [n["code"] for n in update["needs"]], "tasks", len(TASKS))
    for m in MAPS:
        print(m["map"]["key"], "nodes", len(m["map"]["nodes"]), "sources", m["map"]["sources"])
    if problems:
        print("PROBLEMS:")
        for p in problems:
            print(" -", p)
        return 1
    if "--post" in argv:
        print("tasks", call(api, "POST", "/library/tasks", {"tasks": TASKS, "decided_by": BY}))
        r = call(api, "POST", "/graph/updates", update)
        print("update", r["update_id"], r["counts"], r["skipped"])
        if r["skipped"]:
            return 2
    else:
        json.dump(update, sys.stdout if "--print" in argv else open("/dev/null", "w"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
