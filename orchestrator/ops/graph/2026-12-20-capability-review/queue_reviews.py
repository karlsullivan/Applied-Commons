"""Graph reviews after the capability review of 2026-12-20: the 37 capability
candidates that are safety-critical or medical and have no review of their
current revision after updates 645, 648 and 663, and the three candidate
maps. graph-review is a paused job
type, so each job carries a maintainer focus, which puts it at the head of
the queue; the maintainer asked for them spaced out, so each run queues the
next N in ORDER (approved before 645 first, then Group C, then the rest) and
an hourly loop releases them. A record already reviewed at its revision,
already queued, or no longer a candidate is skipped; a queued review of an
earlier revision is cancelled. Runs inside the ac-api container:

    docker exec -i -w /app ac-api python - [--apply] [--next N] < queue_reviews.py
    docker exec -i -w /app ac-api python - --rollback < queue_reviews.py
"""
import json
import os
import sys

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

import graph

ORDER = (
    # approved before update 645, reopened by it
    "safety-fire-co-alarms", "safety-fire-response", "comms-emergency-calling", "health-first-aid",
    "health-medicines-access", "health-primary-care-access", "health-prevention-screening",
    "health-maternal-infant-care", "health-tick-borne-disease-prevention", "water-filtration",
    "san-excreta-treatment", "san-urine-management", "shel-domestic-hot-water",
    "elec-local-generation", "food-dairy-processing", "ws-polymer-recycling",
    # Group C (update 648)
    "mat-organic-processing", "ws-forging", "ws-heat-treatment", "food-animal-feed",
    "water-treatment-selection", "skl-competence-assessment",
    # outside the first batch: corrected from their reviews (closeout2.py, update 663)
    "trans-snow-travel", "mob-passenger-access",
    # the three candidate maps, at their current revision
    "need:safe-breathable-air", "need:household-health-and-home-safety",
    "need:essential-health-care-access",
    # candidates corrected by update 645
    "water-disinfection", "shel-frost-safe-foundation", "safety-radon", "san-greywater-treatment",
    "san-nutrient-recovery", "mnt-fault-response", "mob-safe-handling-transfer",
    "farm-traction-earthmoving", "proc-aeration", "ctrl-condition-monitoring",
    "mech-machine-power", "mech-power-transmission", "food-oil-pressing")
FOCUS = {
    "focus": "independent check before approval, safety-critical or medical",
    "note": "Authorised by the maintainer (capability review 2026-12-20). This capability was "
            "corrected, split, renamed or created from an external review of the catalogue and "
            "is approved only after this review. Check that it names a function, not a "
            "technology; that its name, description, purpose and boundaries with the "
            "capabilities it names are right; that its failure modes are complete and sourced; "
            "and every safety claim. Where an earlier review of it asked for changes, check that "
            "they were made.",
    "pick": False}
MAP_FOCUS = {
    "focus": "independent check of a capability map before approval",
    "note": "Authorised by the maintainer (capability review 2026-12-20). This candidate map was "
            "drafted on 2026-12-14 and changed in the capability rationalisation; it is approved "
            "only after this review of its current revision. Check its boundary, its "
            "capabilities and the conditions on them, its rules at each level, its thresholds "
            "and their sources, and every safety claim.",
    "pick": False}
TAG = "capability review 2026-12-20"
apply = "--apply" in sys.argv
n = int(sys.argv[sys.argv.index("--next") + 1]) if "--next" in sys.argv else len(ORDER)
with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
    with conn.cursor() as cur:
        if "--rollback" in sys.argv:
            cur.execute("UPDATE jobs SET status = 'cancelled', completed_at = NOW(), "
                        "error = %s WHERE job_type = %s AND status = 'queued' "
                        "AND input->'maintainer_focus'->>'note' LIKE %s RETURNING id",
                        (f"rollback ({TAG})", graph.REVIEW, f"%({TAG})%"))
            print("cancelled", [r["id"] for r in cur.fetchall()])
            conn.commit()
            sys.exit(0)
        assert len(set(ORDER)) == len(ORDER)
        items = [tuple(x.split(":", 1)) if ":" in x else ("capability", x) for x in ORDER]
        rows = {}
        for kind, table in (("capability", "capabilities"), ("need", "needs")):
            cur.execute(f"SELECT * FROM {table} WHERE code = ANY(%s)",
                        ([c for k, c in items if k == kind],))
            rows.update({(kind, r["code"]): r for r in cur.fetchall()})
        assert set(rows) == set(items), sorted(set(items) - set(rows))
        made, skipped, stale = [], [], []
        for kind, code in items:
            row = rows[(kind, code)]
            key = f"{graph.REVIEW}:{kind}:{row['id']}:{row['revision']}"
            if row["status"] != "candidate":
                skipped.append((code, row["status"]))
                continue
            if graph.latest_review(cur, kind, row["id"], row["revision"]):
                skipped.append((code, "reviewed"))
                continue
            cur.execute("SELECT id, status FROM jobs WHERE unit_key = %s", (key,))
            job = cur.fetchone()
            if job and job["status"] not in ("cancelled", "failed"):
                skipped.append((code, f"job {job['id']} {job['status']}"))
                continue
            if len(made) >= n:
                continue
            cur.execute("SELECT id, unit_key FROM jobs WHERE job_type = %s AND status = 'queued' "
                        "AND unit_key LIKE %s", (graph.REVIEW, f"{graph.REVIEW}:{kind}:{row['id']}:%"))
            old = cur.fetchall()
            stale += old
            if apply and old:
                cur.execute("UPDATE jobs SET status = 'cancelled', completed_at = NOW(), "
                            "error = %s WHERE id = ANY(%s)",
                            (f"superseded: the record changed ({TAG})", [o["id"] for o in old]))
            if apply:
                payload = json.loads(json.dumps(
                    {**graph.review_input(cur, kind, row),
                     "maintainer_focus": FOCUS if kind == "capability" else MAP_FOCUS},
                    default=str))
                if job:     # held or failed earlier at this revision: queued again
                    cur.execute(
                        "UPDATE jobs SET status = 'queued', worker = 'unassigned', priority = %s, "
                        "input = %s, error = NULL, started_at = NULL, completed_at = NULL, "
                        "lease_until = NULL, attempts = 0 WHERE id = %s RETURNING id",
                        (graph.REVIEW_PRIORITY, Jsonb(payload), job["id"]))
                else:
                    cur.execute(
                        "INSERT INTO jobs (job_type, worker, priority, input, unit_key) "
                        "VALUES (%s, 'unassigned', %s, %s, %s) "
                        "ON CONFLICT (unit_key) WHERE unit_key IS NOT NULL DO NOTHING RETURNING id",
                        (graph.REVIEW, graph.REVIEW_PRIORITY, Jsonb(payload), key))
                r = cur.fetchone()
                made.append((code, r["id"] if r else "exists"))
            else:
                made.append((code, None))
        if apply:
            conn.commit()
left = len(ORDER) - len(skipped) - len(made)
print(("queued" if apply else "would queue"), len(made), made, "| waiting", left,
      "| cancelled", [(s["id"], s["unit_key"]) for s in stale] if apply else stale,
      "| skipped", skipped)
