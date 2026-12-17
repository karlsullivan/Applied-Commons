"""Graph reviews for the capabilities revised on 2026-12-17 (p4_revise.py,
p4_revise_b.py), at their new revision, with the maintainer focus so the paused
job type is claimed. Capabilities only: the three candidate-map reviews stay
cancelled until their criteria research is in. Runs inside the ac-api
container:

    docker exec -i -w /app ac-api python - [--apply] < p4_requeue.py
"""
import json
import os
import sys

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

import graph

FOCUS = {"focus": "independent check before approval",
         "note": "Authorised by the maintainer 2026-12-14. Revised by Claude Code on 2026-12-17 "
                 "from the previous review's findings: check that they were applied correctly "
                 "and completely.",
         "pick": False}
apply = "--apply" in sys.argv

with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM capabilities WHERE status = 'candidate' ORDER BY code")
        made, skipped = [], []
        for row in cur.fetchall():
            key = f"{graph.REVIEW}:capability:{row['id']}:{row['revision']}"
            if graph.latest_review(cur, "capability", row["id"], row["revision"]):
                skipped.append(row["code"])
                continue
            cur.execute("SELECT id, status FROM jobs WHERE unit_key = %s", (key,))
            old = cur.fetchone()
            if old:
                skipped.append(f"{row['code']} (job {old['id']} {old['status']})")
                continue
            payload = json.loads(json.dumps(
                {**graph.review_input(cur, "capability", row), "maintainer_focus": FOCUS},
                default=str))
            job = None
            if apply:
                cur.execute(
                    "INSERT INTO jobs (job_type, worker, priority, input, unit_key) "
                    "VALUES (%s, 'unassigned', %s, %s, %s) "
                    "ON CONFLICT (unit_key) WHERE unit_key IS NOT NULL DO NOTHING RETURNING id",
                    (graph.REVIEW, graph.REVIEW_PRIORITY, Jsonb(payload), key))
                r = cur.fetchone()
                job = r["id"] if r else None
            made.append((row["code"], job))
        if apply:
            conn.commit()
print("queued", len(made), made)
print("skipped", skipped)
