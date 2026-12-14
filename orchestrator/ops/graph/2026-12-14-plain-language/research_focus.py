"""December's queued library-research jobs re-pointed to the research the
maintainer prioritised on 2026-12-14 (task_release.py). The month's quota
(library.MONTHLY_QUOTA) is unchanged: no job is added. Each queued job that
waits on a generic library task takes one released map task instead, with
AC's own payload (library.research_input) and unit key, and the maintainer
focus; the generic task becomes due again next month. The pre-state goes to
stdout; --rollback FILE restores it. Runs inside the ac-api container:

    docker exec -i -w /app ac-api python - [--apply] < research_focus.py > pre.json
"""
import json
import os
import sys

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

import library

# most urgent first: candidate-map safety values, food safety, pack preparation, the soil chain
TASKS = ["map:CM-HOMESAFETY:HS-R1", "map:CM-HOMESAFETY:HS-R2", "map:CM-AIR:AIR-R1", "map:CM-HEALTH:HC-R2",
         "map:CM-PRESERVE:PR-R5", "map:CM-WATER:QA1", "map:CM-FOOD:FD-R3", "map:CM-SOIL:SOIL-R2"]
FOCUS = {"focus": "research the maintainer prioritised", "pick": False,
         "note": "Maintainer's decision 2026-12-14: held research that blocks safety decisions, the reference "
                 "production chains or engineering preparation goes first, within the monthly quota."}

with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
    with conn.cursor() as cur:
        if "--rollback" in sys.argv:
            pre = json.load(open(sys.argv[sys.argv.index("--rollback") + 1]))
            for j in pre:
                cur.execute("UPDATE jobs SET unit_key = %s, input = %s, project_id = %s WHERE id = %s AND status = 'queued'",
                            (j["unit_key"], Jsonb(j["input"]), j["project_id"], j["id"]))
                if cur.rowcount != 1:
                    print("not queued any more, left as it is:", j["id"], file=sys.stderr)
            conn.commit()
            print(f"restored {len(pre)} jobs", file=sys.stderr)
            sys.exit(0)
        cur.execute("SELECT id, unit_key, input, project_id FROM jobs WHERE job_type = %s AND status = 'queued' "
                    "AND worker = 'unassigned' AND created_at >= date_trunc('month', NOW()) "
                    "AND unit_key NOT LIKE %s ORDER BY id", (library.RESEARCH, f"{library.RESEARCH}:map:%"))
        jobs = cur.fetchall()
        cur.execute("SELECT * FROM library_tasks WHERE key = ANY(%s)", (TASKS,))
        tasks = {t["key"]: t for t in cur.fetchall()}
        cur.execute("SELECT unit_key FROM jobs WHERE unit_key = ANY(%s)", ([f"{library.RESEARCH}:{k}" for k in TASKS],))
        taken = [r["unit_key"] for r in cur.fetchall()]
        bad = [k for k in TASKS if k not in tasks or tasks[k]["status"] != "open"
               or tasks[k]["detail"].get("active") is not True or tasks[k]["detail"].get("evidence_generic")]
        if bad or taken or len(jobs) < len(TASKS):
            print("PROBLEMS: tasks not released", bad, "| already have jobs", taken, "| queued jobs", len(jobs),
                  file=sys.stderr)
            sys.exit(1)
        pairs = list(zip(jobs, TASKS))
        print(json.dumps([{k: j[k] for k in ("id", "unit_key", "input", "project_id")} for j, _ in pairs],
                         default=str), flush=True)
        for j, key in pairs:
            payload = json.loads(json.dumps({**library.research_input(cur, tasks[key]), "maintainer_focus": FOCUS},
                                            default=str))
            cur.execute("UPDATE jobs SET unit_key = %s, input = %s, project_id = NULL WHERE id = %s",
                        (f"{library.RESEARCH}:{key}", Jsonb(payload), j["id"]))
            print(f"job {j['id']}: {j['unit_key']} -> {key}", file=sys.stderr)
        if "--apply" in sys.argv:
            conn.commit()
        else:
            conn.rollback()
            print("dry run: rolled back", file=sys.stderr)
