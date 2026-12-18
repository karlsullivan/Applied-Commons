"""Graph reviews at the new revision of the technologies c2_reviews.py
corrected and left for review (REREVIEW there), with the maintainer focus so
the paused job type is claimed. Runs inside the ac-api container:

    docker exec -i -w /app ac-api python - [--apply] < c2_rereview.py
"""
import json
import os
import sys

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

import graph

CODES = ("air-reusable-half-mask", "dry-heated-cabinet", "elec-battery-system",
         "farm-shared-power-modules", "timber-chainsaw-frame-milling",
         "timber-mechanised-sawmilling", "timber-visual-strength-grading", "clo-footwear-making",
         "comms-offline-content")
FOCUS = {"focus": "technology maturity, second review",
         "note": "Authorised by the maintainer (closeout phase 2, 2026-12-18). The record was "
                 "corrected from your earlier review of it: check the corrections, give one "
                 "evidence_maturity finding with its value (E0-E5), source URL and locator, and "
                 "check the safety claims. This is a technology, not one design.",
         "pick": False}
apply = "--apply" in sys.argv
with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM implementations WHERE code = ANY(%s) ORDER BY code", (list(CODES),))
        rows = cur.fetchall()
        assert len(rows) == len(CODES), [r["code"] for r in rows]
        made = []
        for row in rows:
            key = f"{graph.REVIEW}:implementation:{row['id']}:{row['revision']}"
            payload = json.loads(json.dumps(
                {**graph.review_input(cur, "implementation", row), "maintainer_focus": FOCUS},
                default=str))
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
print(made)
