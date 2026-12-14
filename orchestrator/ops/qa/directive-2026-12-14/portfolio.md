# Capability map portfolio, 2026-12-14

Directive 2026-12-14, section 5, for maintainer approval. Live records, graph revision 3602.

All 22 maps are approved: 13 in phase 1 and the nine corrected maps in piece 3 (revision 2978). Approval covers the capability architecture and acceptance framework, not performance, technology suitability or engineering safety. The taxonomy migration placed every map under one of the 18 needs. 194 capabilities are on maps, 6 of them shared by two maps; 22 canonical capabilities are on no map.

## Coverage by need

| Need | Maps | Also served by | Capabilities on no map | Assessment |
|---|---|---|---|---|
| **Physiological** | | | | |
| Air and breathing | — | THERMAL (ventilation) | clean-cooking, shel-indoor-air-cleaning | **Gap.** 24 projects (cookstoves, air purifiers, heat-recovery ventilation, respirators, air monitors), no map |
| Water | WATER | ELECTRIC, SANITATION, INFRA | — | Covered |
| Food and nutrition | FOOD, SOIL, PRESERVE | ELECTRIC, WORKSHOP, WATER, SANITATION, INFRA | food-processing-milling-pressing, food-small-ruminants-bees, food-farm-tools-self-build, food-planning-distribution, clean-cooking | Covered; processing and cooking not on a map |
| Sanitation and hygiene | SANITATION | WATER | mat-essential-chemicals | Covered; bathing and laundry sit on CLOTHING only |
| Shelter and thermal comfort | THERMAL, INFRA, ELECTRIC | CLOTHING, WORKSHOP, TIMBER | mat-mineral-building-materials, mat-ceramics | Covered |
| Clothing and bodily protection | CLOTHING | — | — | Covered |
| Sleep and rest | — | THERMAL | — | Warmth and draughts covered by THERMAL; noise, light and bedding not. 23 projects, mostly window insulation, curtains, acoustic panels, sleep apps |
| **Safety** | | | | |
| Physical and mental health | — | WATER, SANITATION, THERMAL | health-first-aid, health-tick-borne-disease-prevention, safety-radon | **Gap.** 23 projects, mostly neonatal and maternal devices and vaccine refrigeration; one need record without a map |
| Personal safety and protection | CONTINUITY (shared) | COMMS | safety-fire-co-alarms, health-first-aid | **Gap** for injury and household hazards; CONTINUITY covers disruption |
| Mobility and independence | MOBILITY, CARE | WORKSHOP | trans-snow-travel, farm-traction-earthmoving, trans-asset-tracking | Covered |
| Economic and livelihood security | EXCHANGE, LIVELIHOOD | 12 maps | — | Covered |
| Healthy living environment | MATERIALS | FOOD, SOIL, SANITATION | ws-polymer-recycling | Covered for materials, soil and wastewater; outdoor air and climate adaptation not mapped |
| **Belonging** | | | | |
| Relationships and communication | COMMS | CARE | — | Covered (household communications) |
| Community and participation | GOVERNANCE | EXCHANGE, CARE, SHARED | — | Covered |
| **Esteem** | | | | |
| Learning and competence | SKILLS | COMMS (offline knowledge) | — | Covered for practical skills; formal education out of scope |
| Autonomy and self-determination | WORKSHOP, MAINTENANCE, TIMBER, SHARED | SKILLS, GOVERNANCE, LIVELIHOOD | ws-digital-fabrication, ws-electronics-repair, ws-casting-forging, mech-machine-power, mech-power-transmission | Covered; five workshop capabilities with 18 implementations are on no map |
| **Self-actualisation** | | | | |
| Creativity and discovery | — | — | — | Served indirectly by WORKSHOP and SKILLS; no map proposed |
| Meaning and purposeful contribution | — | LIVELIHOOD | — | Served indirectly; no map proposed |

## Overlaps

- Six shared capabilities, all deliberate: soil monitoring, rotation planning and soil water (FOOD, SOIL); harvest cleaning (FOOD, PRESERVE); fault response (MAINTENANCE, WORKSHOP); woodworking (WORKSHOP, TIMBER).
- Duplicate: food-planning-distribution (approved, 2 implementations, on no map) and FD17 food-basket-planning on CM-FOOD describe the same household food planning.
- `also_serves`: 12 maps list their own need, left by the migration; ELECTRIC, INFRA, MATERIALS and SHARED list technical domains.

## Proposed changes

**A. Text only, no change to capabilities or acceptance**

1. Remove each map's own need and any technical domain from `also_serves`.
2. CM-CONTINUITY stays a shared map under Personal safety and protection; its `also_serves` names the needs whose services it protects: Water, Food and nutrition, Shelter and thermal comfort, Sanitation and hygiene, Physical and mental health, Relationships and communication, Economic and livelihood security.
3. CM-COMMS `primary` reads "Relationships and communication; warnings and emergency contact" instead of the domain's name.

**B. Material: each reopens its map for re-approval**

4. CM-WORKSHOP: add ws-digital-fabrication, ws-electronics-repair, ws-casting-forging, mech-machine-power and mech-power-transmission as optional nodes.
5. CM-MATERIALS: add ws-polymer-recycling (optional).
6. CM-FOOD: add food-small-ruminants-bees and food-farm-tools-self-build (optional); retire food-planning-distribution into FD17, moving its 2 implementations.
7. CM-PRESERVE: add food-processing-milling-pressing (optional).
8. CM-SANITATION: add san-bathing-laundry, shared with CLOTHING.
9. CM-MOBILITY: add trans-snow-travel and farm-traction-earthmoving (optional).
10. CM-INFRA: add mat-mineral-building-materials (optional).

**C. New maps: 3 of the 12 candidates**

11. **Safe breathable air** (Air and breathing): clean-cooking, shel-indoor-air-cleaning, safety-radon and H04 ventilation (shared with THERMAL); respiratory protection may need one new capability.
12. **Household health and home safety** (Personal safety and protection, also serving Physical and mental health): develops the existing candidate record "Stay healthy and safe at home far from services" with health-first-aid, safety-fire-co-alarms and health-tick-borne-disease-prevention, plus hazard identification and safe storage of chemicals and medicines. Covers the injury prevention candidate.
13. **Access to essential health care** (Physical and mental health): one map for the essential healthcare, medicines, and maternal and infant health candidates: reaching primary and emergency care, lawful access to medicines, maternal and infant care, vaccine storage (shared with PRESERVE). Bounded like CARE: access and household practice, not clinical provision. Traditional use stays apart from clinical effectiveness; medical devices are safety-critical and stay the maintainer's decision.

Not recommended:

| Candidate | Already covered by |
|---|---|
| Personal and household hygiene | SANITATION, WATER; change 8 |
| Safe and nutritious meal preparation | FOOD (food basket), PRESERVE; changes 6, 7 and 11 |
| Safe and durable shelter construction | INFRA, THERMAL, TIMBER; change 10 |
| Healthy sleeping conditions | THERMAL for warmth and draughts; revisit if noise and light work is wanted |
| Environmental quality | MATERIALS, SANITATION, SOIL, WATER source protection |
| Personal mobility and accessible living | MOBILITY, CARE |
| Education and knowledge access | SKILLS, COMMS offline knowledge |
| Safe access to effective medicines; maternal and infant health | Map 13 |

With these, Sleep and rest, Creativity and discovery, and Meaning and purposeful contribution stay without a map.

## Placements to confirm

- CM-ELECTRIC under Shelter and thermal comfort (household loads); alternative Economic and livelihood security.
- CM-COMMS under Relationships and communication; alternative Personal safety and protection.
- CM-CARE under Mobility and independence; alternative Community and participation.
- CM-MATERIALS under Healthy living environment.
- WORKSHOP, MAINTENANCE, TIMBER and SHARED under Autonomy and self-determination, as the directive places productive capability.

## Priorities

1. A: on approval; no re-approval needed.
2. Changes 4–6: put 25 implementations onto maps and remove the duplicate; reopens WORKSHOP, MATERIALS and FOOD.
3. Map 11, safe breathable air: a physiological need with 24 projects and engineering work (stoves, ventilation, filtration), built mostly from existing capabilities.
4. Map 12, household health and home safety: its record exists; mostly bought equipment and training.
5. Changes 7–10.
6. Map 13, access to essential health care: needs the maintainer's decision on the clinical boundary before drafting.

New maps are drafted as candidates through graph updates and approved as the others were.

## Decisions, 2026-12-14

The maintainer approved A, the placements, changes 4–10 subject to functional relevance ("do not force unmapped capabilities onto maps merely to achieve complete coverage") and the development of maps 11–13. Applied the same day, graph revision 3684 (`ops/graph/2026-12-14-portfolio/portfolio_apply.py`); all 22 maps approved again with their earlier decisions in the notes.

| Change | Capability | Outcome |
|---|---|---|
| 4 | ws-digital-fabrication, ws-electronics-repair | Optional nodes W13, W14; fault response (W10) benefits from them |
| 4 | ws-casting-forging | Optional node W15; machining already benefits from it |
| 4 | mech-machine-power, mech-power-transmission | Not nodes: supporting capabilities, already required by machining, sawmilling and water lifting |
| 5 | ws-polymer-recycling | Not added: its stock is MAT05 for plastics, its moulded parts are fabrication; for the legacy audit |
| 6 | food-small-ruminants-bees | Optional node FD18, gated at improved where goats, sheep or bees are kept (as FD11) |
| 6 | food-farm-tools-self-build | Not a node: soil preparation and weeding benefit from it |
| 6 | food-planning-distribution | Retired into FD17 food-basket-planning with its implementations, dependency and link |
| 7 | food-processing-milling-pressing | Not added: processing is not preservation; part of the meal preparation gap |
| 8 | san-bathing-laundry | Node S12, gated at baseline and improved; shared with CLOTHING |
| 9 | trans-snow-travel, farm-traction-earthmoving | Not nodes: on-site handling, site access routes and log extraction benefit from them |
| 10 | mat-mineral-building-materials | Not a node: structure and foundations benefit from it |

Map 13 covers physical and mental health, prevention, access to medicines, and maternal and infant health care. Clinical interventions and medical devices need appropriate evidence, competent review and the applicable regulatory compliance; technologies are shared across maps without sharing acceptance requirements.

Coverage gaps, recorded and deferred:

- Meal preparation: cooking, food processing (food-processing-milling-pressing) and kitchen hygiene; FOOD stops at harvest and PRESERVE at storage.
- Healthy sleeping conditions: noise, light, bedding and sleep environment beyond THERMAL's warmth and draughts.
- Environmental quality: outdoor air, noise and contamination beyond MATERIALS, SANITATION, SOIL and water source protection.
- Broader education: formal and general education beyond SKILLS and offline knowledge.
