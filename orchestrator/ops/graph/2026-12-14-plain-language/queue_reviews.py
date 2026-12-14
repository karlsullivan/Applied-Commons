"""Independent reviews the maintainer authorised on 2026-12-14: a graph-review
job for every candidate capability and for the three candidate capability
maps, at their current revision, before they are approved. graph-review is a
paused job type, so AC neither enqueues nor claims it on its own; a job whose
input carries maintainer_focus is claimed. The payload is AC's own
(graph.review_input) and the unit key AC's own, so the maintenance pass never
duplicates a job. Runs inside the ac-api container:

    docker exec -i -w /app ac-api python - [--apply] < queue_reviews.py
"""
import json
import os
import sys

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

import graph

FOCUS = {"focus": "independent check before approval",
         "note": "Authorised by the maintainer 2026-12-14: candidates, including those corrected "
                 "on 2026-12-14 by Claude Code, are approved only after this review.",
         "pick": False}
MAPS = ("CM-AIR", "CM-HEALTH", "CM-HOMESAFETY")
apply = "--apply" in sys.argv

with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM capabilities WHERE status = 'candidate' ORDER BY code")
        subjects = [("capability", r) for r in cur.fetchall()]
        cur.execute("SELECT * FROM needs WHERE status = 'candidate' AND map->>'key' = ANY(%s) "
                    "ORDER BY code", (list(MAPS),))
        subjects += [("need", r) for r in cur.fetchall()]
        made, focused, done = [], [], []
        for kind, row in subjects:
            if graph.latest_review(cur, kind, row["id"], row["revision"]):
                done.append(row["code"])
                continue
            key = f"{graph.REVIEW}:{kind}:{row['id']}:{row['revision']}"
            cur.execute("SELECT id, status, input ? 'maintainer_focus' AS f FROM jobs "
                        "WHERE unit_key = %s", (key,))
            old = cur.fetchone()
            if old:
                if old["status"] in ("queued", "cancelled", "failed") and apply:
                    # a cancelled or failed unit is queued again, with the focus
                    cur.execute("UPDATE jobs SET input = input || %s, status = 'queued', "
                                "worker = 'unassigned', attempts = 0, lease_until = NULL, "
                                "completed_at = NULL WHERE id = %s",
                                (Jsonb({"maintainer_focus": FOCUS}), old["id"]))
                focused.append((row["code"], old["id"], old["status"]))
                continue
            payload = json.loads(json.dumps(
                {**graph.review_input(cur, kind, row), "maintainer_focus": FOCUS}, default=str))
            if apply:
                cur.execute(
                    "INSERT INTO jobs (job_type, worker, priority, input, unit_key) "
                    "VALUES (%s, 'unassigned', %s, %s, %s) "
                    "ON CONFLICT (unit_key) WHERE unit_key IS NOT NULL DO NOTHING RETURNING id",
                    (graph.REVIEW, graph.REVIEW_PRIORITY, Jsonb(payload), key))
                r = cur.fetchone()
                made.append((row["code"], r["id"] if r else None))
            else:
                made.append((row["code"], None))
        if apply:
            conn.commit()
print("subjects", len(subjects), "| new jobs", len(made), "| existing jobs given the focus", focused,
      "| already reviewed at this revision", done)
print("first", made[:3], "last", made[-3:])
