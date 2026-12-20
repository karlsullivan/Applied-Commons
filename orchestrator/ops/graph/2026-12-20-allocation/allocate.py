"""Second batch under the maintainer's workstream allocation of 2026-12-19
(packs 20%, woodshop 40%, aquaponics 10%, rationalisation 10%, library and
historical 10%, economics 5%, exploratory 5%), queued 2026-12-20 with slightly
more weight on packs and rationalisation, which ran under their share in the
first batch.

The questions follow up the gaps the first batch's answers reported, and ask
again the two that returned no findings (1659, 1663). Reviews cover the eight
woodshop technologies added 2026-12-20 and candidate technologies never
reviewed. Same mechanisms and checks as 2026-12-19-allocation/allocate.py.

    docker exec -i -w /app ac-api python - [--apply] < allocate.py > batch.json
    docker exec -i -w /app ac-api python - --rollback /tmp/batch.json < allocate.py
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
        "rationalisation 10%, library and historical 10%, economics 5%, exploratory 5%. Second batch "
        "2026-12-20.")
PRIORITY = 0.75
FINDINGS = " Return each value as a finding with its source; an answer with no findings is not usable."

C, I = "capability", "implementation"
QUESTIONS = [
    # --- woodshop production system -------------------------------------------------
    ("woodshop", I, "ws-dust-extraction",
     "Woodshop dust extraction sized for a small shop: airflow each machine needs (m3/h at the hood) for "
     "table saw, planer-thicknesser, bandsaw, sander and router; duct diameter and transport velocity "
     "(TRGS 553, BS EN 12779); measured fine-dust capture of single-stage bag units, cyclones and "
     "workshop vacuums with pre-separators; filter classes (H, M, L dust classes); prices in EUR." + FINDINGS),
    ("woodshop", I, "ws-dust-extraction",
     "Sanding dust, the largest exposure in small woodshops: measured inhalable dust from hand, orbital "
     "and stationary sanding with and without extraction, downdraft sanding tables (open designs, airflow "
     "per m2 of table, measured capture) and on-tool extraction for random-orbit sanders."),
    ("woodshop", C, "ws-woodworking",
     "Floor layout of a small woodshop from reachable sources: Canada Plan Service plans at "
     "csbe-scgab.ca, NDSU and LSU farm-shop plans, HSE woodworking guidance, machine makers' planning "
     "guides (Felder, SCM, Hammer) and woodworking magazine layouts. Give machine clearance zones, "
     "infeed and outfeed lengths, ceiling height and door width for 2.5 m sheets."),
    ("woodshop", C, "ws-woodworking",
     "Open designs published after 1930 for shop-built woodworking machines (bandsaw, table saw, "
     "jointer, router table, panel saw), for example woodgears.ca, Open Source Ecology, Instructables and "
     "magazine plans: licence or copyright terms, materials, cost, documented builds and measured "
     "accuracy or failures."),
    ("woodshop", I, "ws-edge-tool-sharpening",
     "Slow-speed wet grinding for edge tools: wheel material and grit, surface speed, drive and water "
     "trough of commercial wet grinders, documented home-built wet grinders and treadle or hand-cranked "
     "grindstones (public-domain plans included), and how bevel temperature compares with dry "
     "high-speed grinding."),
    ("woodshop", I, "ws-saw-sharpening",
     "Bandsaw and circular saw blades in a small shop: bandsaw blade sharpening, setting, brazing and "
     "welding at home, blade life in softwood (hours or m of cut), when carbide-tipped blades go to a "
     "service, and service prices in Estonia or Finland."),
    ("woodshop", C, "ws-hand-tools-fastening",
     "Gaps left by the first adhesives answer: shear strength of D3 and D4 PVAc joints in EN 205 tests, "
     "minimum application temperatures of one-component polyurethane and epoxy wood adhesives from "
     "technical data sheets, and frost damage to stored PVA (freeze-thaw cycles a product survives)."),
    ("woodshop", C, "ws-safe-workspace",
     "A woodshop that builds machines, jigs or sleds for its own use under Regulation (EU) 2023/1230 "
     "(applies from 14 January 2027): when a shop-built item counts as machinery, what conformity "
     "assessment and technical file own use requires, and how the EN ISO 19085 parts are used as the "
     "safety reference."),
    ("woodshop", C, "ws-safe-workspace",
     "Second-hand woodworking machines in the EU: duties under the Work Equipment Directive 2009/104/EC "
     "for old machines, retrofitting riving knives, crown guards, braked motors and no-volt release, and "
     "the parts and costs to bring a used table saw or planer up to current guarding."),
    ("woodshop", I, "ws-green-woodworking",
     "Green woodworking with riven wood in the Nordic and Baltic region: species that rive well (oak, "
     "ash, birch, aspen, spruce, pine), froe and riving-brake practice, drying riven parts, and measured "
     "service life of hand-split shingles and shakes against sawn ones."),
    ("woodshop", I, "ws-farm-shop-buildings",
     "Heated farm workshops in a cold climate (55 to 62 degrees north): insulation levels, heating by "
     "wood stove, air-source heat pump or floor heating, measured heating energy per m2 per year, "
     "ventilation, and the fire separation and clearances needed where wood dust is present."),
    ("woodshop", I, "ws-digital-readouts",
     "Low-cost digital readouts and dial indicators in an unheated workshop: temperature drift and "
     "moisture failures of capacitive scales, measured accuracy against their stated class, and simple "
     "calibration with gauge blocks or a reference rule."),
    ("woodshop", C, "timber-sawmilling",
     "Shop-built band sawmills and chainsaw mills: measured cutting rate (m2 of sawn face per hour), "
     "kerf, lumber recovery, fuel or power use, blade or chain cost per m3, and recorded injuries; with "
     "documented builds of open designs."),
    ("woodshop", C, "ws-woodworking",
     "Cutting lists and yield in a small shop: open-source cut-list and sheet-nesting optimisers, their "
     "inputs and outputs, and measured yield (usable parts per m3 of rough boards or per sheet) with and "
     "without optimisation."),
    ("woodshop", C, "ws-materials-quality",
     "Wood species a small Estonian shop can buy or saw (spruce, pine, larch, birch, aspen, alder, ash, "
     "oak): density, EN 350 durability class, workability, drying behaviour, typical uses and sawn price "
     "per m3 in EUR."),
    ("woodshop", C, "ws-work-holding",
     "Jigs and fixtures for batches of timber parts: crosscut stop blocks, drilling jigs for screw holes, "
     "router templates and frame-assembly jigs; open designs with licence, and measured time saved per "
     "part."),
    # --- engineering packs -------------------------------------------------------------
    ("packs", I, "ac-bp-st",
     "Rotho Blaas HBS screws to ETA-11/0030 (issues 2020-12-10, 2022-01-18 and 2025-08-20): the "
     "characteristic withdrawal parameter, head pull-through parameter, yield moment and tensile capacity "
     "for 4, 5 and 6 mm screws as declared in each issue, and the same values for 5 mm screws from SPAX "
     "ETA-12/0114, Wurth ASSY ETA-11/0190 and fischer ETA-11/0027." + FINDINGS),
    ("packs", I, "ac-bp-st",
     "Imposed loads for workshop storage shelving: EN 1991-1-1 category E values and the Estonian and "
     "Finnish national annex values, published shelf-load guidance for timber shelving, and typical "
     "weights per shelf metre of tools, boxed fixings, paint tins and timber offcuts."),
    ("packs", I, "ac-bp-st",
     "Tipping and wall anchoring of free-standing or wall-fixed storage racks: guidance in EN 15635 and "
     "EN 15512 and furniture standards (EN 14749, EN 16122), tipping forces and recommended anchors into "
     "timber studs, and recorded rack tip-over accidents."),
    ("packs", I, "ac-bp-wb",
     "Design loads for a timber workbench: bench height by task (planing, assembly), measured forces on "
     "a bench from planing, chopping, hammering and leaning, and the load and racking tests in EN 1730 "
     "and furniture or workbench standards."),
    ("packs", I, "ac-bp-sh",
     "Declared load capacities of commercial sawhorses and work trestles sold in Europe (kg per trestle "
     "or pair, and the test behind the figure), and exactly what AUVA M 264 and BG BAU B 117 require of "
     "self-built timber trestles."),
    ("packs", I, "ac-bp-ch",
     "Protecting a movable hen house in Estonia from foxes, martens, raccoon dogs and goshawks: mesh "
     "size and wire gauge, aprons against digging, electric poultry netting (energiser joules, voltage, "
     "earthing), night closing, and recorded losses with and without each measure."),
    ("packs", I, "ac-bp-ch",
     "Published movable hen-house designs (chicken tractors and skid or wheeled houses) with dimensions, "
     "weight, moving method and towing force on grass, how they are anchored against wind, and recorded "
     "failures such as houses blown over."),
    ("packs", I, "ac-bp-ch",
     "Preservative-treated timber (copper-azole, Tanalith E) in hen houses: whether EU or Estonian rules "
     "allow it in contact with hens, litter or eggs, measured copper or residue transfer to birds or "
     "eggs, and the untreated alternatives used."),
    ("packs", I, "ac-bp-dr",
     "Frost penetration depth in Estonia and Finland by region (EVS, RIL or Finnish building guidance) "
     "and foundations for light timber structures that tolerate frost heave: skids, gravel pads, ground "
     "screws and concrete piers, with published guidance on depth and drainage."),
    ("packs", I, "ac-bp-dr",
     "Wind on free-standing monopitch canopies and light lean-to roofs: EN 1991-1-4 pressure and force "
     "coefficients (7.3, tables 7.6 and 7.7) with blockage under the roof, worked examples, and the "
     "uplift a small timber canopy's posts and ground anchors must resist at v_b = 21 m/s."),
    ("packs", I, "ac-bp-pb",
     "Heat mats and heating cables under propagation benches: power per m2, thermostat control, "
     "electrical safety in a wet greenhouse (RCD, IP rating, cable standards), and fire risk on timber "
     "benches, from manufacturers' instructions and extension guidance."),
    # --- aquaponics engineering ----------------------------------------------------
    ("aquaponics", C, "food-soilless-cultivation",
     "Winter LED lighting for leafy greens and herbs at 58 to 60 degrees north: daily light integral "
     "needed, photon efficacy of current fixtures (umol/J), measured kWh per kg of lettuce, and fixture "
     "prices in EUR."),
    ("aquaponics", C, "food-soilless-cultivation",
     "Plants for cold-water aquaponics (water at 10 to 16 degrees C): leafy greens and herbs that grow at "
     "low root-zone temperature, measured yields, and the iron, potassium and calcium deficiencies that "
     "follow, with supplementation rates."),
    ("aquaponics", C, "food-aquaculture",
     "Fish stock for a small aquaponic unit in Estonia: licensed suppliers of rainbow trout, Arctic char, "
     "perch, carp and tench fingerlings in Estonia, Latvia and Finland, prices, transport, and the "
     "veterinary certificates and registration needed to receive them."),
    ("aquaponics", C, "food-aquaculture",
     "Killing and selling fish from a household aquaponic unit in the EU and Estonia: stunning and "
     "killing rules for farmed fish (Regulation (EC) No 1099/2009 and national rules), and what a "
     "primary producer needs to sell small quantities of whole fish."),
    # --- technical library and historical design research ---------------------------
    ("library", C, "ws-woodworking",
     "Estonian-language woodworking, joinery and carpentry manuals digitised in DIGAR and other Estonian "
     "libraries, published before about 1955: title, author and death year (copyright status), and the "
     "chapters a small shop can use."),
    ("library", C, "ws-woodworking",
     "Public-domain texts from 1900 to 1930 on building machines in school and rural shops (bench "
     "lathes, saw benches, grinders, power drives), for example South Bend's 'How to Make an 8-Inch Bench "
     "Lathe in the School Shop' (1920): Internet Archive identifiers and what each gives."),
    ("library", C, "shel-structure-envelope",
     "Canada Plan Service archive at csbe-scgab.ca: plans relevant to farm workshops, timber storage, "
     "poultry housing and greenhouse benches, with plan numbers, dates, the copying permission printed on "
     "each, and whether metric or imperial."),
    ("library", C, "ws-woodworking",
     "Practical Action and ITDG publications on rural woodworking and carpentry (technical briefs and "
     "books): which are open access, their licence, and the tool and bench designs each contains."),
    ("library", C, "ws-woodworking",
     "USDA Forest Products Laboratory research on machining wood (planing defects, feed speed, cutting "
     "angles, knife wear, sanding) from 1920 to 1980: report numbers, Internet Archive or FPL "
     "identifiers, and the shop rules each establishes."),
    # --- economic and manufacturability assessment ----------------------------------
    ("economics", C, "ws-woodworking",
     "Running power for a rural woodshop in Estonia: network and energy charges for a small rural "
     "connection, the cost and process of raising a connection from 16 A single-phase to 25 or 32 A "
     "three-phase (Elektrilevi), and measured kWh per m3 of timber processed in small shops."),
    ("economics", C, "ws-woodworking",
     "Retail and marketplace prices in Estonia of simple timber products (workbenches, sawhorses, "
     "storage racks, garden benches, raised beds, firewood racks, hen houses), with shop or listing, "
     "date and size, for costing AC's build packs."),
    ("economics", C, "ws-woodworking",
     "Labour cost and productivity of small joinery and carpentry firms in Estonia and Finland: hourly "
     "labour cost (Statistikaamet, Statistics Finland), and published output per worker-hour for simple "
     "timber products."),
    # --- new exploratory research ---------------------------------------------------
    ("exploratory", C, "clo-laundry",
     "Laundry without a mains washing machine in a cold climate: hand-cranked, pedal and plunger washers, "
     "wringers and spin dryers with measured water and energy use and washing performance, and indoor "
     "winter drying (drying rooms, dehumidifiers, kWh per load)."),
    ("exploratory", C, "elec-protection-isolation-transfer",
     "Connecting a backup generator to a rural building in the EU: manual changeover switches and "
     "interlocks versus automatic transfer switches, the HD 60364 requirements, earthing of portable "
     "generators, and Estonian distribution operator rules."),
]

DISCOVERY = {"exploratory": None}  # None: the first gaps with no technology and no scan this period
EXPLORATORY_SCANS = 1
REVIEWS = {"woodshop": ["ws-dust-extraction", "ws-farm-shop-buildings", "ws-timber-workbenches",
                        "ws-edge-tool-sharpening", "ws-saw-sharpening", "ws-green-woodworking",
                        "ws-digital-readouts", "ws-fixed-gauges", "ws-milling-manual", "ws-cnc-control"],
           "packs": ["food-propagation-benches"],
           "rationalisation": ["san-handwashing-facility-basic", "san-composting-chamber",
                               "san-double-vip-fossa-alterna", "san-pour-flush-twin-pit",
                               "san-uddt-dehydration-vaults", "settle-and-decant", "tick-checks-removal",
                               "tick-tbe-vaccination", "alarm-smoke-co", "san-thermophilic-composting",
                               "san-urine-storage-tank", "hand-dug-well-lined"]}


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
                cur.execute("SELECT 1 FROM jobs WHERE unit_key = %s OR (job_type = %s AND status = 'queued' "
                            "AND input->>'capability_id' = %s)",
                            (f"{research.DISCOVERY}:capability:{g['capability']['id']}:{period}",
                             research.DISCOVERY, str(g["capability"]["id"])))
                if cur.fetchone():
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
