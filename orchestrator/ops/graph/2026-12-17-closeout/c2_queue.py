"""Graph reviews for closeout phase 2 (c2_graph.py, update 464): the new
technologies, the pump records of phase 8 (never reviewed), electric motors at
their new revision, and the candidate capability Grow crops without soil, with
the maintainer focus so the paused job type is claimed. Queued reviews of
superseded or since-changed records are cancelled. Runs inside the ac-api
container:

    docker exec -i -w /app ac-api python - [--apply] < c2_queue.py
"""
import json
import os
import sys

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

import graph

TECHS = ("ws-lathe", "ws-lathe-manual", "ws-lathe-cnc", "ws-milling", "ws-milling-cnc",
         "mech-motor-induction", "mech-motor-pm", "food-aquaponics-media-bed",
         "food-aquaponics-nft", "food-aquaponics-dwc", "mech-electric-motors", "centrifugal-pump",
         "centrifugal-pump-sealed", "centrifugal-pump-magnetic", "mechanical-shaft-seal",
         "magnetic-coupling", "pump-seal-replacement")
CAPS = ("food-soilless-cultivation",)
TECH_FOCUS = {"focus": "technology maturity",
              "note": "Authorised by the maintainer (closeout phase 2, 2026-12-18). This record is "
                      "a technology, not one design: establish how mature it is in general from "
                      "engineering references, standards and documented field use, give one "
                      "evidence_maturity finding with its value (E0-E5), source URL and locator, "
                      "check the description and the failure modes, and list missing hazards.",
              "pick": False}
CAP_FOCUS = {"focus": "independent check before approval",
             "note": "Authorised by the maintainer (decision 2026-12-17, closeout phase 2): a new "
                     "candidate capability on the food map, approved only after this review.",
             "pick": False}
apply = "--apply" in sys.argv
with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM implementations WHERE code = ANY(%s)", (list(TECHS),))
        rows = [("implementation", r, TECH_FOCUS) for r in cur.fetchall()]
        cur.execute("SELECT * FROM capabilities WHERE code = ANY(%s)", (list(CAPS),))
        rows += [("capability", r, CAP_FOCUS) for r in cur.fetchall()]
        assert len(rows) == len(TECHS) + len(CAPS), sorted(r["code"] for _, r, _ in rows)
        # Queued reviews of these records at an older revision, and of the superseded ones.
        cur.execute(
            "SELECT j.id, i.code FROM jobs j JOIN implementations i "
            "ON j.unit_key LIKE 'graph-review:implementation:' || i.id || ':%%' "
            "WHERE j.job_type = 'graph-review' AND j.status = 'queued' "
            "AND (i.status = 'rejected' OR (i.code = ANY(%s) "
            "AND j.unit_key <> 'graph-review:implementation:' || i.id || ':' || i.revision))",
            (list(TECHS),))
        stale = cur.fetchall()
        if apply and stale:
            cur.execute("UPDATE jobs SET status = 'cancelled', completed_at = NOW(), "
                        "error = 'superseded: the record was rejected or changed (closeout phase 2)' "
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
                    (graph.REVIEW, 0.7, Jsonb(payload), key))
                r = cur.fetchone()
                made.append((row["code"], r["id"] if r else "exists"))
            else:
                made.append((row["code"], None))
        if apply:
            conn.commit()
print("cancelled", [(s["id"], s["code"]) for s in stale])
print("queued", made)
