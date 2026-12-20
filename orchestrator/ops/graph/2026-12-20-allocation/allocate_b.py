"""Third batch under the maintainer's workstream allocation of 2026-12-19, queued
2026-12-20 at the maintainer's request so the worker has a full day of work
while the capability ranking step is built. Same mechanisms as
2026-12-20-allocation/allocate.py, plus OPEN: candidate questions the workers
proposed, opened as they stand (rollback returns them to candidate with their
old priority).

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
        "rationalisation 10%, library and historical 10%, economics 5%, exploratory 5%. Third batch "
        "2026-12-20.")
PRIORITY = 0.75
FINDINGS = " Return each value as a finding with its source; an answer with no findings is not usable."

C, I = "capability", "implementation"
QUESTIONS = [
    # --- woodshop production system -------------------------------------------------
    ("woodshop", C, "ws-woodworking",
     "Labour per operation in a small joinery shop: carpentry and joinery estimating manuals (labour "
     "units for mortise and tenon, dovetails, ripping, crosscutting, planing, assembly), time-and-motion "
     "studies, and hand-tool against machine times where published." + FINDINGS),
    ("woodshop", C, "ws-safe-workspace",
     "Electrical installation of a small woodshop: wiring and socket layout for machines, IP ratings and "
     "equipment for areas with combustible wood dust (IEC 60079-31, HD 60364-4-42 and -5-51), RCD and "
     "motor protection, emergency stops and no-volt release."),
    ("woodshop", C, "ws-safe-workspace",
     "Lighting a woodshop: illuminance for woodworking machines and benches in EN 12464-1, the "
     "stroboscopic effect of flickering LED or fluorescent light on rotating blades and cutters, flicker "
     "metrics (SVM, PstLM) and fixtures that avoid it."),
    ("woodshop", C, "ws-hand-tools-fastening",
     "Applying finishes in a small shop: brushing, rolling and spraying (HVLP, airless) compared on "
     "material use and finish quality, solvent and VOC rules for small users (Directive 2004/42/EC and "
     "national rules), spray booth ventilation and fire precautions, and waste disposal."),
    ("woodshop", C, "ws-woodworking",
     "Steam bending in a small shop: species and moisture content that bend well, steam box designs and "
     "steaming time per thickness, bending straps and forms, minimum radii, measured breakage rates, and "
     "the products it suits."),
    ("woodshop", C, "timber-drying",
     "Small solar and dehumidification kilns for a woodshop: open designs (for example the Virginia Tech "
     "solar kiln), capacity in m3, drying time and final moisture content for 25 to 50 mm softwood at "
     "northern latitudes, energy use, and checking for defects." + FINDINGS),
    ("woodshop", C, "timber-residue-use",
     "Heating a workshop with its own shavings, sawdust and offcuts: wood-waste stoves and burners, "
     "feeding and storage of residues, emissions rules for small appliances (EN 16510, Ecodesign "
     "2015/1185), fire separation from dusty areas, and insurers' conditions."),
    ("woodshop", C, "ws-metrology",
     "Setting up and checking woodworking machines: aligning the table saw blade and fence, jointer "
     "tables and fence, and planer beds with dial indicators, squares and straightedges; the tolerances "
     "used in machine acceptance tests (ISO 7984 and related) and for practical woodwork."),
    # --- engineering packs -------------------------------------------------------------
    ("packs", I, "ac-bp-wb",
     "Screwed timber joints under repeated loads: how screw connections in workbenches, trestles and "
     "racks loosen or wear with use, test data on cyclic loading of wood screws, and measures that "
     "prevent it (screw type, pre-drilling, glue, bolts, retightening)."),
    ("packs", I, "ac-bp-dr",
     "Firewood and timber drying sheds from forestry and extension bodies (Finnish Forest Centre, UK "
     "Forestry Commission, US and Canadian extension): published designs with dimensions, cladding and "
     "airflow, and measured drying of the stored wood."),
    ("packs", I, "ac-bp-pb",
     "Hygiene of greenhouse propagation benches: plant pathogens (Pythium, Phytophthora, Fusarium) that "
     "persist on timber and other bench surfaces, cleaning and disinfecting methods that are safe on "
     "untreated wood, and sealants or coverings that make benches cleanable."),
    ("packs", I, "ac-bp-sh",
     "Assembly instructions that non-experts can follow: research on assembly instruction design "
     "(drawings against text, step size, error rates in user tests), open-hardware documentation "
     "studies, and how makers test their instructions before release."),
    # --- aquaponics engineering ----------------------------------------------------
    ("aquaponics", C, "food-soilless-cultivation",
     "Pumps for small aquaponic units: submersible and inline AC pumps, DC pumps and airlifts compared on "
     "measured flow per watt at the heads used, kWh per day, service life and failure modes, and keeping "
     "flow through a power cut."),
    # --- technical library and historical design research ---------------------------
    ("library", C, "ws-woodworking",
     "Swedish and Finnish sloyd (slojd, kasityo) teaching manuals from 1880 to 1950 on Runeberg, Finna "
     "and the Internet Archive: titles, authors and death years, the tools and graded exercises each "
     "teaches, and what an adult beginners' course could take from them."),
    ("library", C, "ws-tool-sharpening",
     "Farm shop work manuals from US and Canadian agricultural colleges and extension services, 1910 to "
     "1960 (for example Brace and Mayne, Farm Shop Work, 1915): titles, identifiers, copyright status, "
     "and their methods for tool fitting, sharpening and repair."),
    # --- economic and manufacturability assessment ----------------------------------
    ("economics", C, "timber-supply",
     "Buying logs in Estonia for own sawing: prices per m3 for spruce, pine and birch sawlogs and their "
     "grades, from RMK auctions and private sellers, minimum lots and delivery, compared with sawn board "
     "prices for the same species."),
]
# Candidate questions the workers proposed, opened as they stand.
OPEN = [("woodshop", 1137), ("rationalisation", 1181), ("aquaponics", 1469), ("exploratory", 1331)]

DISCOVERY = {"exploratory": []}
EXPLORATORY_SCANS = 0
REVIEWS = {"rationalisation": ["ceramic-pot-filter", "biosand-filter-concrete", "san-vault-storage-ash-lime",
                               "san-manual-emptying-ppe", "fab-commodity-welder"]}


def focus(stream):
    return {"focus": f"workstream allocation: {stream}", "pick": False, "note": NOTE}


def rollback(cur, path):
    batch = json.load(open(path))
    new = [q["id"] for q in batch["questions"] if not q.get("opened")]
    cur.execute("UPDATE questions SET status = 'parked' WHERE id = ANY(%s) AND status = 'open' RETURNING id",
                (new,))
    parked = len(cur.fetchall())
    for q in batch["questions"]:
        if q.get("opened"):
            cur.execute("UPDATE questions SET status = 'candidate', priority = %s WHERE id = %s AND status = 'open'",
                        (q["was_priority"], q["id"]))
    keys = [f"{research.LITERATURE}:question:{q['id']}" for q in batch["questions"]]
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
        # candidate questions opened as they stand
        for stream, qid in OPEN:
            cur.execute("SELECT q.id, q.status, q.priority, q.question, "
                        "COALESCE(q.subject_capability_id, i.capability_id) AS cap FROM questions q "
                        "LEFT JOIN implementations i ON i.id = q.subject_implementation_id WHERE q.id = %s", (qid,))
            row = cur.fetchone()
            if row is None or row["status"] != "candidate":
                problems.append(f"question {qid} is {row and row['status']}")
                continue
            cur.execute("SELECT EXISTS (SELECT 1 FROM capability_serves s WHERE s.basis = 'map' "
                        "AND s.capability_id = %s) AS ok", (row["cap"],))
            if not cur.fetchone()["ok"]:
                problems.append(f"question {qid}: capability not on an approved map, would never run")
                continue
            cur.execute("UPDATE questions SET status = 'open', priority = %s WHERE id = %s", (PRIORITY, qid))
            out["questions"].append({"id": qid, "workstream": stream, "opened": True,
                                     "was_priority": float(row["priority"]) if row["priority"] is not None
                                     else None, "question": row["question"]})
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
