"""Text corrections (release section 9) and the capabilities the maps lacked.

Research-process notes in candidate capabilities are rewritten as the open
question they leave; the raw research records keep the notes. Each rewrite
names the start of the item it replaces; None drops a duplicate."""
from qa_common import mc

REWRITE = {
    "elec-power-conversion-control": [
        ("Bootstrap level B6 on record",
         "Bootstrap level B6 uses AC's own scale, which has no external definition."),
        ("OpenEMS production-deployment claims",
         "OpenEMS deployment figures (53 countries, 15-20k monthly users) are reported by the "
         "project; no independent audit is known."),
        ("OpenInverter independent-replication evidence",
         "Independent replications of OpenInverter are documented only in forum and video "
         "posts, not in published build reports."),
    ],
    "safety-fire-co-alarms": [
        ("UL 217 / UL 2034 certification levels",
         "The alarm performance thresholds of UL 217 and UL 2034 (referenced by NFPA 72) have "
         "not been checked against the standards' text."),
        ("Exact photoelectric-vs-ionization performance comparison",
         "Whether photoelectric or ionization alarms respond better to wood-stove smoke is not "
         "established in the sources reviewed; CPSC reports ionization alarms are more common, "
         "not that they are safer for solid-fuel fires."),
    ],
    "safety-radon": [
        ("Full EVS 840:2023 PDF text",
         "EVS 840:2023 (radon protection in buildings) is sold by the Estonian standards body; "
         "its clauses are cited from secondary Estonian summaries, not from the standard."),
        ("IAEA radon page",
         "Measurement and non-smoker risk statements rest on WHO and US EPA guidance; the IAEA "
         "radon guidance has not been checked."),
        ("Estonia national radon action plan primary text",
         "Estonia's national radon action plan is cited from secondary summaries, not from its "
         "primary text."),
    ],
    "san-excreta-treatment": [
        ("Exact pathogen/threshold tables in the WHO 1998",
         "Pathogen thresholds come from the Compendium's summary of WHO's 1998 guidelines on "
         "excreta use in agriculture, not from the guidelines themselves."),
        ("Independent third-party field reports for the creativenergie",
         "The creativenergie and goscommons digester builds are documented only in their own "
         "repositories; no independent field report is known."),
        ("Bootstrap-level definitions (B0-B6)",
         "Bootstrap levels use AC's own scale, which has no external standard."),
    ],
    "water-filtration": [
        ("CAWST v10 concrete mix ratio",
         "The concrete mix ratio of the CAWST version 10 biosand filter (manual sections 4-5) "
         "has not been checked."),
        ("Field diarrhoea-reduction figures",
         "The field diarrhoea-reduction figures (30-47% biosand, 60-70% ceramic) come from SSWM "
         "and CDC pages that have not been re-checked."),
    ],
    "water-household-treatment": [
        ("The prior attempt's notes referenced a peer-reviewed Mawhinney",
         "The protozoa removal claim (over 2 log) rests on an MDPI 2020 review; the Mawhinney et "
         "al. 2002 field study has not been checked and none of its figures are used."),
        ("WHO/UNICEF Household Water Treatment and Safe Storage",
         "The recontamination hazard rests on the MDPI review and the CAWST manual; WHO/UNICEF "
         "household water treatment guidance has not been checked."),
        ("A specific peer-reviewed (non-vendor) efficacy study",
         "The silver ceramic pot filter's 99.09% figure comes from a practitioner organisation "
         "(PFP); no independent peer-reviewed efficacy study has been checked."),
        ("Applied Commons' own 'cawst-bsf-factsheet-2009'",
         "The record cites 'cawst-bsf-factsheet-2009', which has not been located; the same "
         "facts are supported by the MDPI 2020 review and the CAWST version 10 manual."),
        ("The record's 'serves' source 'cawst-bsf-factsheet-2009'", None),
    ],
    "ws-polymer-recycling": [
        ("Precise Precious Plastic field-deployment counts",
         "Precious Plastic deployment figures (1,100 workspaces, 56 countries, 1,400,000 kg a "
         "year) are reported by the project and have not been independently checked."),
    ],
}

#: Implementation text the API cannot revise without losing its source links
#: (validation answers export source ids): one guarded statement each.
IMPLEMENTATION_SQL = [
    ("water-aguaclara-design",
     "Installed and tested by the assistant 2026-12-01: 474 of 476 tests pass (internal run).",
     "Its test suite passed 474 of 476 tests when installed on 2026-12-01."),
]

NEW_CAPABILITIES = [
    {"code": "comms-emergency-calling", "name": "Reach emergency services",
     "description": "Calling the emergency number from the house and work areas: a phone with "
                    "coverage where people are, the number and the location known, and the call "
                    "path kept working through power and network outages. Verified by safe "
                    "non-emergency methods, never by calling the emergency number to test.",
     "purpose": "Lets anyone at the property summon help.",
     "routes": [mc.R("Mobile phone with coverage at the house", "purchase"),
                mc.R("Fixed or VoIP line with backup power", "service"),
                mc.R("Satellite emergency messaging device", "purchase",
                     note="Where there is no mobile coverage; check the service where applied.")],
     "failure_modes": ["no coverage indoors or in work areas", "phone battery flat in an outage",
                       "location not given or not known"],
     "uncertainties": ["Signal level needed for dependable calls indoors (map:CM-COMMS:QA1)."],
     "safety_critical": True, "confidence": "unknown"},
]


def rewrite(code, items):
    """The capability's uncertainties with its rewrites applied; every
    rewrite must match exactly one item."""
    out, used = [], set()
    for item in items:
        hit = [(p, new) for p, new in REWRITE[code] if item.startswith(p)]
        if len(hit) > 1:
            raise ValueError(f"{code}: two rewrites match {item[:40]!r}")
        if hit:
            used.add(hit[0][0])
            if hit[0][1] is not None:
                out.append(hit[0][1])
        else:
            out.append(item)
    missing = [p for p, _ in REWRITE[code] if p not in used]
    if missing:
        raise ValueError(f"{code}: no item starts with {missing}")
    return out


#: Field changes to candidate capabilities (technology neutrality, section 6).
CHANGES = {
    "shel-ventilation-moisture": {
        "name": "Ventilation and moisture control",
        "description": "Fresh air supplied and moisture and pollutants removed from occupied "
                       "rooms: natural, extract or balanced ventilation, with or without heat or "
                       "energy recovery, and humidity control.",
    },
}
