"""Graph reviews after closeout phase 7: the 26 safety-critical capabilities
the rationalisation left candidate (approved only after a review of their
current revision), and heat-pellet-stove and mech-electric-motors, corrected
by reviews.py from reviews that recommend revise. Stale queued reviews of them
are cancelled. Runs inside the ac-api container, after reviews.py --apply:

    docker exec -i -w /app ac-api python - [--apply] < queue_reviews.py
"""
import json
import os
import sys

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

import graph

AUTH = "Authorised by the maintainer (closeout phase 7, 2026-12-18). "
CAP = {"focus": "independent check before approval, safety-critical",
       "note": AUTH + "This safety-critical capability was rewritten or confirmed in the "
               "capability rationalisation and is approved only after this review. Check that it "
               "names a function, not a technology; that its description, purpose and failure "
               "modes are right and sourced; and every safety claim. Where an earlier review of "
               "it asked for changes, check that they were made.",
       "pick": False}
TECH = {"focus": "technology maturity, second review",
        "note": AUTH + "The record was corrected from your earlier review of it: check the "
                "corrections, give one evidence_maturity finding with its value (E0-E5), source "
                "URL and locator, and check the safety claims. This is a technology, not one "
                "design.",
        "pick": False}
CAPS = ("ctrl-condition-monitoring", "elec-battery-storage", "farm-traction-earthmoving",
        "food-animal-feed", "food-grain-milling", "food-oil-pressing", "heat-distribution",
        "heat-storage", "mat-organic-processing", "mech-machine-power", "mech-power-transmission",
        "mnt-fault-response", "mnt-tasks-triggers", "mob-passenger-access",
        "mob-safe-handling-transfer", "proc-aeration", "safety-radon", "san-greywater-treatment",
        "san-nutrient-recovery", "shel-frost-safe-foundation", "skl-competence-assessment",
        "trans-snow-travel", "water-disinfection", "water-treatment-selection", "ws-casting",
        "ws-forging")
IMPLS = {"heat-pellet-stove": TECH, "mech-electric-motors": TECH}
PRIORITY = 0.7
apply = "--apply" in sys.argv
with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM capabilities WHERE code = ANY(%s)", (list(CAPS),))
        rows = [("capability", r, CAP) for r in cur.fetchall()]
        cur.execute("SELECT * FROM implementations WHERE code = ANY(%s)", (list(IMPLS),))
        rows += [("implementation", r, IMPLS[r["code"]]) for r in cur.fetchall()]
        assert len(rows) == len(CAPS) + len(IMPLS), sorted(r["code"] for _, r, _ in rows)
        bad = [r["code"] for _, r, _ in rows if r["status"] != "candidate" or not r["safety_critical"]]
        assert not bad, f"not safety-critical candidates: {bad}"
        current = [f"{graph.REVIEW}:{k}:{r['id']}:{r['revision']}" for k, r, _ in rows]
        prefixes = [f"{graph.REVIEW}:{k}:{r['id']}:" for k, r, _ in rows]
        cur.execute("SELECT id, unit_key FROM jobs WHERE job_type = %s AND status = 'queued' "
                    "AND unit_key LIKE ANY(%s) AND NOT unit_key = ANY(%s)",
                    (graph.REVIEW, [p + "%" for p in prefixes], current))
        stale = cur.fetchall()
        if apply and stale:
            cur.execute("UPDATE jobs SET status = 'cancelled', completed_at = NOW(), "
                        "error = 'superseded: the record changed (closeout phase 7)' "
                        "WHERE id = ANY(%s)", ([s["id"] for s in stale],))
        made = []
        for kind, row, focus in sorted(rows, key=lambda x: x[1]["code"]):
            key = f"{graph.REVIEW}:{kind}:{row['id']}:{row['revision']}"
            payload = json.loads(json.dumps(
                {**graph.review_input(cur, kind, row), "maintainer_focus": focus}, default=str))
            if apply:
                cur.execute(
                    "INSERT INTO jobs (job_type, worker, priority, input, unit_key) "
                    "VALUES (%s, 'unassigned', %s, %s, %s) "
                    "ON CONFLICT (unit_key) WHERE unit_key IS NOT NULL DO NOTHING RETURNING id",
                    (graph.REVIEW, PRIORITY, Jsonb(payload), key))
                r = cur.fetchone()
                made.append((row["code"], row["revision"], r["id"] if r else "exists"))
            else:
                made.append((row["code"], row["revision"], None))
        if apply:
            conn.commit()
print("cancelled", [(s["id"], s["unit_key"]) for s in stale])
print("queued", made)
