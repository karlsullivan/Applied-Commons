"""Graph reviews after c2b_safety.py and c2b_aqua.py (updates 465 and 466): the
four technologies the maintainer marked safety-critical, the two fish
technologies, the candidate capability Farm fish, and Grow crops without soil
at its new revision. Stale queued reviews of these records are cancelled.
Runs inside the ac-api container:

    docker exec -i -w /app ac-api python - [--apply] < c2b_queue.py
"""
import json
import os
import sys

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

import graph

AUTH = "Authorised by the maintainer (closeout phase 2, 2026-12-18). "
SAFETY = {"focus": "technology maturity, second review, safety-critical",
          "note": AUTH + "The maintainer marked this technology safety-critical. It was corrected "
                  "from your earlier review: check the corrections, give one evidence_maturity "
                  "finding with its value (E0-E5), source URL and locator, and check every safety "
                  "claim and failure mode against sources. This is a technology, not one design.",
          "pick": False}
DRYING = dict(SAFETY, note=SAFETY["note"] + " Also give the drying endpoints with sources (water "
              "activity or moisture content by product) and the scope for meat and fish: what "
              "pre-treatment makes them safe to dry.")
TECH = {"focus": "technology maturity",
        "note": AUTH + "This record is a technology, not one design: establish how mature it is "
                "in general from engineering references, standards and documented field use, give "
                "one evidence_maturity finding with its value (E0-E5), source URL and locator, "
                "check the description and the failure modes, and list missing hazards.",
        "pick": False}
CAP = {"focus": "independent check before approval",
       "note": AUTH + "A candidate capability on the food map, approved only after this review.",
       "pick": False}
IMPLS = {"cold-absorption": SAFETY, "cold-solar-adsorption": SAFETY,
         "cold-vapour-compression": SAFETY, "dry-solar-drying": DRYING,
         "food-fish-pond-culture": TECH, "food-fish-ras": TECH}
CAPS = {"food-aquaculture": CAP, "food-soilless-cultivation": CAP}
apply = "--apply" in sys.argv
with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM implementations WHERE code = ANY(%s)", (list(IMPLS),))
        rows = [("implementation", r, IMPLS[r["code"]]) for r in cur.fetchall()]
        cur.execute("SELECT * FROM capabilities WHERE code = ANY(%s)", (list(CAPS),))
        rows += [("capability", r, CAPS[r["code"]]) for r in cur.fetchall()]
        assert len(rows) == len(IMPLS) + len(CAPS), sorted(r["code"] for _, r, _ in rows)
        current = [f"{graph.REVIEW}:{k}:{r['id']}:{r['revision']}" for k, r, _ in rows]
        prefixes = [f"{graph.REVIEW}:{k}:{r['id']}:" for k, r, _ in rows]
        cur.execute("SELECT id, unit_key FROM jobs WHERE job_type = %s AND status = 'queued' "
                    "AND unit_key LIKE ANY(%s) AND NOT unit_key = ANY(%s)",
                    (graph.REVIEW, [p + "%" for p in prefixes], current))
        stale = cur.fetchall()
        if apply and stale:
            cur.execute("UPDATE jobs SET status = 'cancelled', completed_at = NOW(), "
                        "error = 'superseded: the record changed (closeout phase 2)' "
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
print("cancelled", [(s["id"], s["unit_key"]) for s in stale])
print("queued", made)
