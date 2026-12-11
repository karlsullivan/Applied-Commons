# Applied Commons capability-graph updates (prepared 2026-12-01: sanitation, electricity, water, shelter, food production, food storage)

Candidate updates for POST /graph/updates, in the GraphUpdate shape defined in
orchestrator/app/graph.py (checked against it with tools/check.py at commit de1315c):

- sanitation.json - NEW capability map: Safe management of human excreta
  (need, Minimum/Baseline/Improved thresholds from FSM TWiG 2021, JMP and WHO 2018;
  5 capabilities; 25 designs incl. all catalogue sanitation projects).
- energy.json - NEW capability map: Reliable household electricity (ESMAP Multi-Tier
  Framework thresholds; 7 capabilities) plus 4 capabilities for the energy catalogue
  entries that are not electricity (cooking, heating, winter growing, cold storage); 24 designs.
- water.json - the water catalogue entries assessed and placed on the existing
  safe-drinking-water map, plus the two capabilities that map is missing
  (household and community water treatment); 12 designs.
- shelter.json - NEW capability map: A warm, dry, healthy dwelling in a cold climate
  (WHO 2018: 18 °C and insulation; WHO 2009 dampness; Passive House as the improved level;
  8 capabilities; 33 designs incl. the shelter and indoor-air catalogue entries).
- food_production.json - NEW capability map: Enough nutritious food produced locally, year-round
  (Sphere 6.1: 2,100 kcal; WHO healthy diet: 400 g fruit and veg a day; 9 capabilities incl.
  aquaponics as its own capability; 31 designs).
- food_storage.json - NEW capability map: Harvest kept safe and nutritious until eaten
  (FDA 4 °C / -18 °C, USDA canning, UMaine storage table; 9 capabilities; 25 designs).
- workshop.json - NEW capability map: Make and repair tools, machines and spare parts locally
  (AC's first acceptance problem; B1/B3/B4 thresholds; 11 capabilities aligned to library CAP codes;
  machining compared across purchase, recondition, CNC retrofit, Gingery bootstrap, open designs; 31 designs).
- communications.json - NEW capability map: Stay connected, warned and informed in a rural home
  (backhaul options from Estonian rural users, EE-ALARM, Meshtastic, LibreMesh, LoRaWAN, offline maps; 14 designs).
- health_safety.json - NEW capability map: Stay healthy and safe at home far from services
  (IFRC first aid, Where There Is No Doctor, TBE vaccination, CO alarms (mandatory with solid fuel), radon/EVS 840; 8 designs).
  Medical devices are deliberately not mapped: they need an independently reviewed medical map.
- transport.json - NEW capability map: Move people, goods and materials year-round
  (road vehicles, cargo cycles, VESC, snow travel, excavator/tractor/LifeTrac/NorTrackTor, OSE Power Cube and Universal Rotor; 19 designs).
  Import communications.json before health_safety.json (shared source and a dependency).
- farm-shortlist.csv - every assessed design in one sortable table (bootstrap,
  claimed vs sourced evidence, climates, licence, capital, skills, field history).

Each design carries bootstrap level, claimed evidence level, validation answers
(SUPPORTED only with an external source, otherwise INFERRED or UNKNOWN), comparison
fields, licence class and safety-critical flag. tools/finalise.py adds a sourced
evidence_maturity assessment at the LOWER bound of each claim, so AC's supported
level is conservative.

Import (run where the orchestrator is reachable):

    python3 import_graph.py --dry-run http://<host>:<port> sanitation.json energy.json water.json shelter.json food_production.json food_storage.json workshop.json communications.json health_safety.json transport.json
    python3 import_graph.py http://<host>:<port> sanitation.json energy.json water.json shelter.json food_production.json food_storage.json workshop.json communications.json health_safety.json transport.json

Import in this order: later maps refer to capabilities and sources in earlier ones
(energy before shelter: shelter refers to energy capabilities and
refines the shared space-heating-cold-climate capability; food maps use sanitation,
energy and shelter capabilities).

"@cap:<name>" references to the existing safe-water capabilities, and catalogue
project names, are resolved against the running orchestrator; anything unresolved
is reported and left out. Everything arrives as candidates for maintainer decision;
safety-critical records still go through graph-review.

Proposed by "claude-assistant (prepared for the maintainer)"; origin "maintainer".

## Catalogue gaps (gaps.json, gaps.csv)

Gaps the seven maps exposed, shaped for AC's maintainer endpoints (policy section 4d):
10 named projects for POST /projects/suggest (as candidates, not priorities) and
6 focused-discovery topics for POST /categories/{id}/discover (pick=false).
Rebuild with `python3 build_gaps.py`. Send with:

    python3 import_gaps.py --dry-run http://<host>:<port>     # resolve category ids, post nothing
    python3 import_gaps.py http://<host>:<port>               # suggestions only
    python3 import_gaps.py --discover http://<host>:<port>    # also queue focused discoveries
    python3 import_gaps.py --only high --discover http://...  # just the high-ranked ones

Focused discoveries are claimed ahead of the queue, so they are opt-in.

## Site priorities

A site-specific ranking of these designs for the maintainer's own land was made with
this package. It is private and is not part of this public copy.
