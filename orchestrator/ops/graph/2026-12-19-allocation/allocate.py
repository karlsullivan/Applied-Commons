"""Steer the research worker towards the maintainer's workstream allocation of
2026-12-19: packs 20%, woodshop 40%, aquaponics 10%, rationalisation 10%,
library and historical 10%, economics 5%, exploratory 5%.

Only existing mechanisms: research questions on a technical subject (the
maintenance pass turns each open one into a literature-collection job),
discovery scans of capability gaps and graph reviews of candidate
technologies, both paused types claimed because their input carries
maintainer_focus. The payloads and unit keys are AC's own, so the maintenance
pass never duplicates a job. Shares are by job count, interleaved.

Runs inside the ac-api container; dry run unless --apply; stdout is the batch
record, which --rollback FILE undoes (open questions parked, queued jobs
cancelled):

    docker exec -i -w /app ac-api python - [--apply] < allocate.py > batch.json
"""
import json
import os
import sys
import time

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

import graph
import main
import research

NOTE = ("Maintainer's workstream allocation 2026-12-19: packs 20%, woodshop 40%, aquaponics 10%, "
        "rationalisation 10%, library and historical 10%, economics 5%, exploratory 5%.")
PRIORITY = 0.75

C, I = "capability", "implementation"
QUESTIONS = [
    # --- woodshop production system -------------------------------------------------
    ("woodshop", C, "ws-woodworking",
     "Which machines does a one- or two-person production woodshop need to turn air-dried rough-sawn "
     "softwood boards into finished parts (crosscut, rip, flatten, thickness, edge-joint, drill, rout, "
     "sand)? For each generic machine type give typical motor power (kW), supply (230 V single-phase or "
     "400 V three-phase), floor area including infeed and outfeed, and the hand-tool alternative."),
    ("woodshop", C, "ws-woodworking",
     "Combination planer-thicknesser versus separate jointer and thicknesser for a small shop: width and "
     "depth-of-cut capacity, feed rate (m/min), motor power, flatness and thickness tolerance achieved, "
     "knife or spiral-cutterhead upkeep, failure modes, and new and used prices in EUR."),
    ("woodshop", C, "ws-woodworking",
     "Ripping and crosscutting in a small shop: table saw, track saw, sliding mitre saw and bandsaw "
     "compared on accuracy, cut quality, throughput, dust and injury risk. Give published injury and "
     "kickback statistics (HSE, CPSC or insurers) and the safety devices that reduce them (riving knife, "
     "guards, push sticks, flesh-sensing brakes)."),
    ("woodshop", C, "ws-woodworking",
     "Open or public-domain designs for shop-built woodworking machines: bandsaw, table saw, jointer, "
     "lathe, router table, drill-press stand, panel saw. For each: publisher, year, licence or copyright "
     "status, materials, documented builds and measured performance. Search Gutenberg, Internet Archive "
     "(US works before 1930), USDA, Canada Plan Service, ATL, CD3WD and Practical Action."),
    ("woodshop", C, "ws-tool-sharpening",
     "Keeping a woodshop's cutting tools sharp: chisels and plane irons, planer knives, circular and "
     "bandsaw blades, hand saws, drill and router bits. Give methods (bench stones, diamond plates, "
     "slow-speed wet grinder, honing guides, saw filing and setting, resharpening services), angles and "
     "grit sequences, time per tool, intervals, and the cost of the kit in EUR."),
    ("woodshop", C, "ws-tool-sharpening",
     "Open or public-domain designs for sharpening equipment (slow-speed wet grinders, honing guides, saw "
     "vices and setting tools, planer-knife grinding jigs): licence, materials, documented builds and "
     "the accuracy they achieve."),
    ("woodshop", C, "ws-safe-workspace",
     "Wood dust exposure in a small shop: the EU binding limit for hardwood dust (Directive (EU) 2017/2398, "
     "2 mg/m3 from 2023), national limits for softwood dust (Estonia, Finland, UK EH40), measured "
     "exposures by machine with and without extraction, and which extraction or respiratory protection "
     "brings a small shop within the limits."),
    ("woodshop", C, "ws-safe-workspace",
     "Dust extraction for a small woodshop: single-stage bag units, cyclone separators and workshop "
     "vacuums with pre-separators. Give the airflow each machine needs (m3/h), duct velocity and sizing, "
     "measured capture at the tool, filter class (L, M or H under EN 60335-2-69), noise, power and cost "
     "in EUR, including test data for shop-built separators such as the Thien baffle."),
    ("woodshop", C, "ws-safe-workspace",
     "Fire and explosion hazards in a small woodshop: dust accumulation limits (NFPA 664), self-heating of "
     "oily rags from linseed oil and other drying oils, storing finishes and solvents, heating a dusty "
     "room (stoves, electric heaters), electrical protection (RCDs, enclosure ratings) and extinguisher "
     "choice."),
    ("woodshop", C, "ws-safe-workspace",
     "Noise and machine guarding in a European woodshop: typical noise levels by machine (dB(A)), action "
     "values under Directive 2003/10/EC, the scope of the EN ISO 19085 series, how the Machinery "
     "Regulation (EU) 2023/1230 treats self-built and second-hand machines, and the guarding such a "
     "machine needs before use."),
    ("woodshop", C, "ws-hand-tools-fastening",
     "Wood adhesives for workshop and outdoor products: PVA classes D2 to D4 (EN 204), polyurethane, "
     "epoxy and hide glue compared on strength, water resistance, open and clamp time, minimum working "
     "temperature in an unheated shop, freeze tolerance in storage, shelf life and price per kg in EUR."),
    ("woodshop", C, "ws-hand-tools-fastening",
     "Finishes for outdoor timber products in a cold, wet climate, biocide-free where possible: raw and "
     "boiled linseed oil, linseed-oil paint, pine tar, tung oil, water-based acrylic, and end-grain "
     "preservatives (copper or borate). Give field durability data (Nordic studies preferred), recoat "
     "interval, drying time at low temperature, VOC content and cost per m2."),
    ("woodshop", C, "ws-metrology",
     "Measuring and marking for a small woodshop: squares, marking gauges, rules and tapes (accuracy "
     "classes under the Measuring Instruments Directive 2014/32/EU), and timber moisture meters (pin and "
     "pinless) against oven-dry results (EN 13183-1 to -3). Give accuracy, the checks a user can do "
     "without a lab, and cost."),
    ("woodshop", C, "timber-drying",
     "Target moisture content for workshop products made from air-dried stock: furniture and benches "
     "indoors, racks and shelters outdoors; equilibrium moisture content in heated and unheated workshops "
     "through a northern European year; acclimatisation time; and how 16 to 20% stock moves once made into "
     "indoor items (FPL Wood Handbook and Nordic data)."),
    ("woodshop", C, "mat-collection-storage",
     "Storing timber and sheet goods in a workshop: stickered stacks, vertical versus horizontal sheet "
     "storage, floor space per m3, humidity control in an unheated building, and measured losses from "
     "warp, stain and mould."),
    ("woodshop", C, "timber-residue-use",
     "Woodshop residues: shavings, sawdust and offcuts produced per m3 of stock by operation; their uses "
     "(poultry litter, briquettes or pellets from small presses with density and energy figures, fuel for "
     "heating the shop, mulch, compost); and which residues (treated timber, MDF) must be kept out of each "
     "use."),
    ("woodshop", C, "ws-woodworking",
     "Layout of a one- or two-person production woodshop: floor area, machine spacing and workflow from "
     "stock to finished product, ceiling height and door width for sheet goods, with published layouts "
     "(ILO, Practical Action, FPL, Canada Plan Service, vocational school guides)."),
    ("woodshop", C, "ws-woodworking",
     "Power for a rural woodshop: starting currents of 2 to 3 kW single-phase motors, running three-phase "
     "machines from single-phase supply (inverter drives, static and rotary converters) with efficiency "
     "and cost, typical household supply limits in the Nordic and Baltic countries, and generator or "
     "off-grid sizing for intermittent machine loads."),
    ("woodshop", C, "ws-woodworking",
     "Hand tools versus machines: measured or recorded times for ripping, crosscutting, planing, "
     "mortising and dovetailing by hand and by machine, the skill and training each needs, and when a "
     "hand-tool shop is the practical choice. Historical trade manuals are welcome sources."),
    ("woodshop", I, "ws-cnc-routing",
     "What a full-sheet CNC router (1.2 x 2.4 m; Maslow and open gantry designs) adds to a small woodshop "
     "for flat-pack parts and jigs: accuracy, cutting speed, build or purchase cost in EUR, power, dust, "
     "the free CAD/CAM chain, maintenance and failure modes, with documented community builds."),
    ("woodshop", C, "ws-work-holding",
     "Clamping and work holding for panel glue-ups and frame assembly: clamp types and how many a small "
     "shop needs, clamping pressure for glue joints, shop-made alternatives (wedges, cauls, holdfasts, "
     "wooden vices) and open or public-domain vice and holdfast designs, with costs."),
    ("woodshop", C, "ws-woodworking",
     "Wood turning in a small rural shop: pole, treadle and electric lathes; what such a shop makes "
     "(tool handles, pegs, dowels, bowls); speeds, power and safety; and public-domain lathe plans."),
    ("woodshop", C, "timber-grading",
     "Visual strength grading by a small producer: what is needed to grade spruce and pine to C18 or C24 "
     "under EN 14081-1 and INSTA 142 (training, certification, factory production control), whether "
     "ungraded or self-graded timber may be used in one's own structures, and reject rates for sawn "
     "timber from small logs."),
    ("woodshop", C, "ws-hand-tools-fastening",
     "Joints for the timber products a small shop makes (benches, racks, trestles, shelters): structural "
     "screws with an ETA, bolts and traditional joints (mortise and tenon, half lap, bridle) compared on "
     "characteristic strength (EN 1995-1-1 or test data), time to make, tooling and outdoor durability."),
    # --- engineering packs -------------------------------------------------------------
    ("packs", I, "ac-bp-dr",
     "Characteristic ground snow load (s_k) and fundamental basic wind velocity (v_b,0) for Estonia under "
     "the Estonian national annexes to EN 1991-1-3 and EN 1991-1-4: zone values or maps with edition, from "
     "any public secondary source (building regulations, design guides, theses, JRC reports on nationally "
     "determined parameters). Say which values come from the annex itself and which are indicative."),
    ("packs", I, "ac-bp-pb",
     "Nationally determined parameters for EN 1995-1-1 in Estonia: gamma_M for solid timber and for "
     "connections, k_cr, and any national change to 8.7.2 (withdrawal) or Table 8.2 (spacing), from public "
     "secondary sources; with the Finnish annex for comparison."),
    ("packs", I, "ac-bp-pb",
     "Buying strength-graded (EN 14081-1, C18 or C24) and preservative-treated (use class 3 or 4, EN 335 and "
     "EN 351) construction timber in small quantities in Estonia: retail and builders' merchant sources, "
     "sizes stocked (45 x 95, 45 x 145, 22 x 95), price per metre or m3 in EUR, and how the grade and "
     "treatment are marked."),
    ("packs", I, "ac-bp-st",
     "Rotho Blaas HBS screws, ETA-11/0030: characteristic withdrawal parameter, head pull-through, yield "
     "moment and tensile capacity for 4, 5 and 6 mm screws, what changed between the 2022 and later "
     "issues, and equivalent 5 mm screws with an ETA from other makers (SPAX, Wurth ASSY, Fischer, "
     "Heco) with their declared values."),
    ("packs", I, "ac-bp-st",
     "Steel angle and shelf brackets for a timber rack screwed to a timber-frame wall (45 x 95 studs): "
     "manufacturer-declared capacities and how they are declared (ETA, test report), for brackets sold in "
     "the Nordic and Baltic countries."),
    ("packs", I, "ac-bp-ch",
     "Rules in Estonia for keeping a small flock of hens in a movable, floorless house: welfare "
     "requirements (space, perches, nests, litter, light), the scope of Directive 1999/74/EC for flocks "
     "under 350 birds, registration of poultry keeping, and whether a movable animal shelter needs a "
     "building permit or notice."),
    ("packs", I, "ac-bp-ch",
     "Racking resistance of a small timber-framed end wall with a door opening: EN 1995-1-1 9.2.4 "
     "simplified analysis (methods A and B) for walls with openings, worked examples, how its results "
     "compare with the AWC SDPWS perforated shear wall method, and the hold-downs each needs."),
    ("packs", I, "ac-bp-ch",
     "Roof sheets for small animal shelters (profiled steel, polycarbonate, bitumen fibre): manufacturers' "
     "span tables for batten spacing of 500 to 600 mm under snow loads of 1.25 to 2.0 kN/m2, fixing "
     "pattern, and declared wind-uplift capacity, for products sold in Estonia or Finland."),
    ("packs", I, "ac-bp-wb",
     "Existing open workbench designs: historical (Roubo, Nicholson, Moxon), government plans (Canada Plan "
     "Service, USDA) and open-hardware repositories, each with licence or copyright status, materials, "
     "stability or load data and documented builds, compared with a screwed construction-timber frame."),
    ("packs", I, "ac-bp-sh",
     "Which European or national standard covers work trestles and sawhorses, its load and stability "
     "tests, and recorded failure modes of screwed timber sawhorses in use."),
    ("packs", I, "ac-bp-dr",
     "Air-drying sawn spruce and pine in a stack outdoors in the Nordic and Baltic climate: stacking rules "
     "(sticker size and spacing, foundation height, roof overhang, orientation) from FPL-GTR-117 and Nordic "
     "guidance, and measured drying rates and final moisture content for 25 to 50 mm boards by season."),
    ("packs", I, "ac-bp-pb",
     "Greenhouse propagation benches: published designs (height, width, slat spacing), loads from "
     "saturated trays and pots (kg/m2), and untreated timbers or other materials that last in wet "
     "greenhouse conditions."),
    ("packs", I, "ac-bp-wb",
     "Simple physical tests a builder can run on a timber workbench, rack or trestle before use: proof "
     "loading with sandbags or water containers, deflection and racking measurement, published test "
     "methods for furniture and storage racks, and how small makers record the results."),
    ("packs", I, "ac-bp-ch",
     "Winter use of a mobile chicken house in a cold climate: minimum temperatures for laying hens, "
     "ventilation rates and condensation control, insulation, keeping water from freezing, and published "
     "designs or field reports from northern climates."),
    # --- aquaponics engineering ----------------------------------------------------
    ("aquaponics", C, "food-aquaculture",
     "Cold-water fish for aquaponics in northern Europe (rainbow trout, Arctic char, perch, carp, tench, "
     "crayfish): temperature range, growth rate, feed conversion, oxygen need, stocking density, rules on "
     "keeping each species in the EU and Estonia, and where fingerlings can be bought."),
    ("aquaponics", C, "food-soilless-cultivation",
     "Measured winter energy use of small aquaponic units at 50 to 60 degrees north: water and air heating, "
     "lighting, insulation measures and heat pumps, from unit reports, theses and extension trials."),
    ("aquaponics", C, "food-soilless-cultivation",
     "Biological filtration for small aquaponic units: media beds, moving-bed bioreactors and trickling "
     "filters compared on specific surface area, nitrification rate per m2 at 10 to 25 C, sizing rules "
     "(FAO TP589, SRAC 451 to 454), start-up time, and open designs."),
    ("aquaponics", C, "food-aquaculture",
     "Solids removal and aeration in small recirculating units: swirl separators and radial-flow settlers "
     "with sizing and measured removal, air-pump sizing per kg of fish, and backup aeration through power "
     "cuts (battery air pumps, oxygen reserve)."),
    ("aquaponics", C, "food-soilless-cultivation",
     "Food safety in aquaponics: measured E. coli, Salmonella and Listeria in water, produce and fish, the "
     "hygiene practices that control them, and EU food hygiene rules that apply to a small producer "
     "selling vegetables and fish."),
    ("aquaponics", C, "food-soilless-cultivation",
     "Running a household aquaponic unit: logged labour per week (feeding, testing, cleaning, planting, "
     "harvest), sludge produced per kg of feed and its nutrient content and use, and the edible fillet "
     "yield of common aquaponic fish."),
    # --- technical library and historical design -----------------------------------
    ("library", C, "ws-woodworking",
     "Public-domain woodworking, joinery and carpentry manuals: survey Gutenberg, Internet Archive, "
     "Runeberg and DIGAR for titles with author, year, copyright status and which chapters give methods a "
     "shop can follow today (joints, sharpening, machine setting, finishing)."),
    ("library", C, "store-root-cellar",
     "USDA Farmers' Bulletins and Canada Plan Service plans for farm structures: root cellars and cold "
     "rooms, poultry houses, drying sheds and farm workshops. List plan or bulletin numbers, subject, "
     "copyright or licence status and where each can be downloaded."),
    ("library", C, "ws-woodworking",
     "Human-powered workshop machines in historical sources: pole and treadle lathes, great-wheel drives, "
     "treadle scroll and band saws, pit and frame saws. Sources with drawings and dimensions, public-domain "
     "status, and documented modern rebuilds."),
    ("library", C, "skl-learning-materials",
     "Openly licensed teaching material for woodworking and carpentry: vocational curricula, open courses "
     "and video series, with licence, language (Estonian, Finnish or English) and coverage of machine "
     "safety."),
    ("library", C, "food-aquaculture",
     "New Alchemy Institute publications on fish culture and bioshelters (Journal of the New Alchemists, "
     "the Ark): what exists, where it is digitised, licence or copyright status, and the measured results "
     "they report."),
    ("library", C, "winter-protected-cultivation",
     "Historical and extension literature on protected cultivation in cold climates: cold frames, "
     "manure-heated hotbeds, passive solar greenhouses, Nordic greenhouse guides. Measured temperatures "
     "and yields, licence or copyright status."),
    ("library", C, "timber-sawmilling",
     "Historical and extension manuals on small-scale sawmilling (pit sawing, frame saws, small circular "
     "and band mills) from FAO, USDA, Practical Action and Nordic forestry bodies: recovery rates, labour "
     "per m3 and licence or copyright status."),
    ("library", C, "shel-structure-envelope",
     "Digitised Nordic and Baltic manuals on traditional timber building (log building, farm buildings, "
     "workshops) in Runeberg, DIGAR and Finna: titles, years, copyright status and what each covers."),
    # --- economics and manufacturability ---------------------------------------------
    ("economics", I, "ac-bp-dr",
     "Estonian retail prices in EUR, with shop, date and unit, for: profiled roof sheets, 16 to 32 mm "
     "gravel, roofing screws, galvanised steel straps, ground anchors, end-grain wood preservative, D3 PVA "
     "glue, wall plugs and screws for timber-frame walls, and 400 x 400 mm paving slabs."),
    ("economics", C, "ws-woodworking",
     "Cost of equipping a small woodshop in EUR at three levels (hand tools only; portable power tools; "
     "stationary machines), new and second-hand in the Baltic and Nordic markets, with expected tool life "
     "and running costs (electricity, blades, abrasives)."),
    ("economics", C, "ws-woodworking",
     "Batch production of simple timber products (workbenches, trestles, racks, benches, small shelters) "
     "in a small shop: labour per unit, the saving from jigs, templates and CNC-cut parts, and published "
     "data from small enterprises and vocational workshops."),
    ("economics", C, "timber-sawmilling",
     "Mobile sawmilling services in Estonia and Finland: price per m3 or per hour, minimum jobs, and the "
     "price gap between own logs sawn and air-dried and bought graded timber."),
    ("economics", C, "food-soilless-cultivation",
     "Capital and running cost in EUR at 2026 prices of a household aquaponic unit (tanks, pumps, media, "
     "pipework, heating), compared with FAO TP589's 2013 cost tables."),
]

DISCOVERY = {"woodshop": ["ws-woodworking", "ws-tool-sharpening", "ws-safe-workspace",
                          "ws-hand-tools-fastening", "ws-metrology", "ws-work-holding",
                          "timber-residue-use"],
             "exploratory": None}  # None: the first 4 other gaps with no technology, most basic layer first
EXPLORATORY_SCANS = 4
REVIEWS = {"woodshop": ["ws-fixture-tables", "ws-modular-storage", "tools-farm-workshop-self-build",
                        "ws-drilling", "ws-grinding"],
           "aquaponics": ["food-aquaponics", "food-aquaponics-dwc", "food-aquaponics-nft",
                          "food-hydroponics"],
           "rationalisation": ["mech-motor-induction", "mech-motor-pm", "heat-masonry-heater",
                               "shel-frost-protected-shallow-foundation", "shel-passive-house-envelope",
                               "store-root-cellar-practice", "water-conventional-treatment",
                               "household-chlorination", "san-vip-latrine", "san-single-pit-latrine"]}


def focus(stream):
    return {"focus": f"workstream allocation: {stream}", "pick": False, "note": NOTE}


def rollback(cur, path):
    batch = json.load(open(path))
    qids = [q["id"] for q in batch["questions"]]
    cur.execute("UPDATE questions SET status = 'parked' WHERE id = ANY(%s) AND status = 'open' RETURNING id",
                (qids,))
    parked = len(cur.fetchall())
    keys = [f"{research.LITERATURE}:question:{i}" for i in qids]
    jids = [j["id"] for j in batch["jobs"]]
    cur.execute("UPDATE jobs SET status = 'cancelled' WHERE status = 'queued' AND (id = ANY(%s) OR unit_key = ANY(%s)) "
                "RETURNING id", (jids, keys))
    print(f"parked {parked} questions, cancelled {len(cur.fetchall())} queued jobs", file=sys.stderr)


def interleave(items):
    """Spread each workstream evenly through the batch."""
    by = {}
    for it in items:
        by.setdefault(it[0], []).append(it)
    keyed = [((i + 0.5) / len(v), n, it) for n, v in enumerate(by.values()) for i, it in enumerate(v)]
    return [it for _, _, it in sorted(keyed)]


with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
    with conn.cursor() as cur:
        if "--rollback" in sys.argv:
            rollback(cur, sys.argv[sys.argv.index("--rollback") + 1])
            conn.commit()
            sys.exit(0)
        problems, out = [], {"questions": [], "jobs": []}
        # questions: subject live, and picked up by the maintenance pass (capability on an approved map)
        for stream, kind, code, text in interleave(QUESTIONS):
            table = "capabilities" if kind == C else "implementations"
            cur.execute(f"SELECT id, status FROM {table} WHERE code = %s AND status <> 'rejected'", (code,))
            row = cur.fetchone()
            if row is None:
                problems.append(f"no live {kind} {code}")
                continue
            cur.execute("SELECT EXISTS (SELECT 1 FROM capability_serves s WHERE s.basis = 'map' AND s.capability_id = "
                        "COALESCE(%s, (SELECT capability_id FROM implementations WHERE id = %s))) AS ok",
                        (row["id"] if kind == C else None, row["id"] if kind == I else None))
            if not cur.fetchone()["ok"]:
                problems.append(f"{code}: capability not on an approved map, question would never run")
                continue
            cur.execute("SELECT id FROM questions WHERE question = %s", (text,))
            if cur.fetchone():
                problems.append(f"already asked: {text[:60]}")
                continue
            cur.execute("INSERT INTO questions (question, status, priority, subject_capability_id, "
                        "subject_implementation_id) VALUES (%s, 'open', %s, %s, %s) RETURNING id",
                        (text, PRIORITY, row["id"] if kind == C else None, row["id"] if kind == I else None))
            out["questions"].append({"id": cur.fetchone()["id"], "workstream": stream, "subject": code,
                                     "question": text})
        # discovery scans of capability gaps (paused type: claimed only with the focus)
        period = int(time.time() // (research.DISCOVERY_PERIOD_DAYS * 86400))
        gaps = {g["capability"]["code"]: g for g in main._capability_gaps(cur)}
        named = {c for v in DISCOVERY.values() if v for c in v}
        if DISCOVERY["exploratory"] is None:
            others = []
            for code, g in gaps.items():
                if code in named:
                    continue
                if main._capability_technologies(cur, g["capability"]["id"]):
                    continue
                others.append((g["layer"] or 9, code))
            DISCOVERY["exploratory"] = [c for _, c in sorted(others)[:EXPLORATORY_SCANS]]
        for stream, codes in DISCOVERY.items():
            for code in codes:
                g = gaps.get(code)
                if g is None:
                    problems.append(f"discovery: {code} is not a capability gap")
                    continue
                cap = g["capability"]
                key = f"{research.DISCOVERY}:capability:{cap['id']}:{period}"
                cur.execute("SELECT id FROM jobs WHERE unit_key = %s OR (job_type = %s AND status = 'queued' "
                            "AND input->>'capability_id' = %s)", (key, research.DISCOVERY, str(cap["id"])))
                if cur.fetchone():
                    problems.append(f"discovery: {code} already has a scan this period or waiting")
                    continue
                payload = {"capability_id": cap["id"], "category_id": g["category_id"],
                           **research.capability_discovery_input(
                               cap, main._capability_maps(cur, code), main._capability_technologies(cur, cap["id"]),
                               main._capability_known(cur, cap["id"])),
                           "maintainer_focus": focus(stream)}
                cur.execute("INSERT INTO jobs (job_type, worker, priority, input, unit_key) "
                            "VALUES (%s, 'unassigned', %s, %s, %s) RETURNING id",
                            (research.DISCOVERY, research.LAYER_SCORE.get(g["layer"], 0.4) * 0.6,
                             Jsonb(json.loads(json.dumps(payload, default=str))), key))
                out["jobs"].append({"id": cur.fetchone()["id"], "workstream": stream,
                                    "job_type": research.DISCOVERY, "subject": code})
        # graph reviews of candidate technologies at their current revision
        for stream, codes in REVIEWS.items():
            for code in codes:
                cur.execute("SELECT * FROM implementations WHERE code = %s AND status = 'candidate'", (code,))
                row = cur.fetchone()
                if row is None:
                    problems.append(f"review: {code} is not a candidate")
                    continue
                if graph.latest_review(cur, "implementation", row["id"], row["revision"]):
                    problems.append(f"review: {code} already reviewed at revision {row['revision']}")
                    continue
                key = f"{graph.REVIEW}:implementation:{row['id']}:{row['revision']}"
                cur.execute("SELECT id, status FROM jobs WHERE unit_key = %s", (key,))
                old = cur.fetchone()
                payload = Jsonb(json.loads(json.dumps(
                    {**graph.review_input(cur, "implementation", row), "maintainer_focus": focus(stream)},
                    default=str)))
                if old and old["status"] != "cancelled":
                    problems.append(f"review: {code} has job {old['id']} ({old['status']})")
                    continue
                if old:
                    # a cancelled unit is queued again with the current input; rollback cancels it again
                    cur.execute("UPDATE jobs SET input = %s, status = 'queued', worker = 'unassigned', attempts = 0, "
                                "lease_until = NULL, completed_at = NULL, error = NULL WHERE id = %s RETURNING id",
                                (payload, old["id"]))
                else:
                    cur.execute("INSERT INTO jobs (job_type, worker, priority, input, unit_key) "
                                "VALUES (%s, 'unassigned', %s, %s, %s) RETURNING id",
                                (graph.REVIEW, graph.REVIEW_PRIORITY, payload, key))
                out["jobs"].append({"id": cur.fetchone()["id"], "workstream": stream,
                                    "job_type": graph.REVIEW, "subject": code, "requeued": bool(old)})
        counts = {}
        for x in out["questions"] + out["jobs"]:
            counts[x["workstream"]] = counts.get(x["workstream"], 0) + 1
        total = sum(counts.values())
        print(json.dumps(out, indent=1))
        print("by workstream:", {k: f"{v} ({100 * v // total}%)" for k, v in counts.items()}, "total", total,
              file=sys.stderr)
        print("exploratory scans:", DISCOVERY["exploratory"], file=sys.stderr)
        print("PROBLEMS:" if problems else "no problems", *problems, sep="\n  ", file=sys.stderr)
        if "--apply" in sys.argv and not problems:
            conn.commit()
            print("applied", file=sys.stderr)
        else:
            conn.rollback()
            print("rolled back (dry run or problems)", file=sys.stderr)
