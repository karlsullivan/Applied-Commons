"""Legacy audit corrections the maintainer approved on 2026-12-14
(ops/qa/directive-2026-12-14/legacy-audit.md). Nothing is deleted:
- duplicate graph sources become aliases (bibliographic.alias_of) and their
  claims move to the kept key;
- four missing project relations are recorded;
- the two duplicate projects are merged through AC's own merge, which keeps
  the duplicate's records under status 'merged';
- the three water telemetry modules are folded into water-level-telemetry-node;
  the other two keep their rows, marked as superseded;
- two modules are linked to their projects.
The pre-state goes to stdout as JSON before anything changes; --rollback FILE
puts it back. Runs inside the ac-api container:

    docker exec -i -w /app ac-api python - [--apply] < legacy_fix.py > pre.json
    docker cp pre.json ac-api:/tmp/legacy-pre.json
    docker exec -i -w /app ac-api python - --rollback /tmp/legacy-pre.json < legacy_fix.py
"""
import copy
import json
import os
import sys
import urllib.request

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

DAY = "2026-12-14"
API = "http://127.0.0.1:8000"

# duplicate source id -> kept source id
SOURCES = {27: 85, 353: 85, 228: 401, 400: 401, 292: 39, 450: 426, 319: 199, 320: 200}

RELATIONS = [
    (461, 181, "part-of", "LifeTrac is the tractor of the Global Village Construction Set."),
    (475, 454, "part-of", "The barn ventilation plan is one plan in the Canada Plan Service archive."),
    (237, 433, "part-of", "Passive refrigeration is a CCHRC research project published in its technical library."),
    (371, 99, "uses", "The telemedicine-consult module is a module for OpenMRS."),
]

# duplicate project -> kept project, why
MERGES = [
    (468, 231, "the same MIT D-Lab design page"),
    (442, 148, "Kelley et al. 2014 (Sensors 14(4):7142) documents the wash4all design; both cite "
               "the repository and the paper"),
]
PROJECTS = sorted({x for d, k, _ in MERGES for x in (d, k)})

KEEP_MODULE, GONE_MODULES = "water-level-telemetry-node", ("tank-level-monitor", "water-storage-telemetry-node")
LINKS = {"ac-emon-th-temperature-node": 153, "point-of-use-biosand-filter": 250}
SHARED = "multiparam-water-quality-probe"
MODULES = (KEEP_MODULE, *GONE_MODULES, *LINKS, SHARED)


def rows(cur, sql, args=()):
    cur.execute(sql, args)
    return [dict(r) for r in cur.fetchall()]


def snapshot(cur):
    dup = list(SOURCES)
    return {
        "assessments": rows(cur, "SELECT id, source_id FROM graph_assessments WHERE source_id = ANY(%s)", (dup,)),
        "sources": rows(cur, "SELECT id, key, bibliographic FROM graph_sources WHERE id = ANY(%s)",
                        (dup + list(SOURCES.values()),)),
        "relations_before": rows(cur, "SELECT a, b, kind FROM project_relations WHERE (a, b, kind) IN "
                                 "(SELECT * FROM unnest(%s::bigint[], %s::bigint[], %s::text[]))",
                                 ([r[0] for r in RELATIONS], [r[1] for r in RELATIONS], [r[2] for r in RELATIONS])),
        "projects": rows(cur, "SELECT to_jsonb(p) AS row FROM projects p WHERE id = ANY(%s) OR merged_into = ANY(%s)",
                         (PROJECTS, PROJECTS)),
        "project_categories": rows(cur, "SELECT to_jsonb(c) AS row FROM project_categories c WHERE project_id = ANY(%s)",
                                   (PROJECTS,)),
        "project_relations": rows(cur, "SELECT to_jsonb(r) AS row FROM project_relations r WHERE a = ANY(%s) OR b = ANY(%s)",
                                  (PROJECTS, PROJECTS)),
        "questions": rows(cur, "SELECT id, project_id, status FROM questions WHERE project_id = ANY(%s)", (PROJECTS,)),
        "jobs": rows(cur, "SELECT id, status, error, completed_at, lease_until FROM jobs "
                          "WHERE project_id = ANY(%s) AND status = 'queued'", (PROJECTS,)),
        "modules": rows(cur, "SELECT code, maturity, cost_eu, cost_low_income, projects, spec FROM modules "
                             "WHERE code = ANY(%s)", (list(MODULES),)),
    }


def fold(mods):
    """The kept module with the content the other two carry that it lacks."""
    m = copy.deepcopy(mods[KEEP_MODULE])
    s = m["spec"]
    s["purpose"] = ("Solar or low-power ultrasonic level sensor on a storage tank. Reports level, estimated "
                    "volume and, with a flow sensor, consumption to the local MQTT broker, and warns of low "
                    "level and of water left standing too long. Works without internet or a phone.")
    notes = {"Ultrasonic level sensor, waterproof (JSN-SR04T class)":
             "AJ-SR04M in the reference build: 0.2-4 m range, blind below about 20 cm.",
             "MCU + radio (ESP32-C3 class, ESPHome)":
             "ESP32-C3 Supermini or Seeed XIAO ESP32C3 in the reference build.",
             "PV + charge controller + LiFePO4 pack (5 V class)":
             "Reference build: 6 V panel of about 2 W, 6 V MPPT charging module, 1S Li-ion cell with BMS; "
             "LiFePO4 lasts more cycles. The cell is replaced every one to two years.",
             "IP44 enclosure + cable glands": "Or the 3D-printed enclosure in the reference repository."}
    for line in s["bom"]:
        if line["part"] in notes:
            line["notes"] = f"{line['notes']} {notes[line['part']]}".strip()
    if not any(l["part"].startswith("Wires") for l in s["bom"]):
        s["bom"].append({"part": "Wires, USB cable, mounting bracket and hardware", "notes": "Local hardware store.",
                         "quantity": 1.0, "unit_cost_eu": 2.0, "unit_cost_low_income": 2.5})
        m["cost_eu"], m["cost_low_income"] = m["cost_eu"] + 2.0, m["cost_low_income"] + 2.5
    s["variants"] = s["variants"] + [
        "level + water-quality probe (shares multiparam-water-quality-probe)",
        "tank sizes 100-2000 L: full and empty distances set in the ESPHome lambda",
        "tanks under 50 L: a float gauge, as the ultrasonic sensor's range does not suit them"]
    s["notes"] = (s["notes"] + " Field notes from the reference design (Techposts/solar-water-level-sensor, MIT; "
                  "one contributor, six-month run): its shipped YAML has no deep sleep despite the low-power claim, "
                  "so add ESPHome deep_sleep with a 1-5 minute cycle for low-sun months; the ultrasonic blind spot "
                  "makes 'full' a virtual datum; a built-in web server means it runs without Home Assistant. "
                  f"Absorbs tank-level-monitor and water-storage-telemetry-node ({DAY}).")
    s["cost_eu"], s["cost_low_income"] = m["cost_eu"], m["cost_low_income"]
    return m


def post(path, body):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def apply(conn, write):
    with conn.cursor() as cur:
        pre = snapshot(cur)
        print(json.dumps(pre, default=str), flush=True)
        keys = {s["id"]: s["key"] for s in pre["sources"]}
        cur.execute("UPDATE graph_assessments SET source_id = m.keep, revision = nextval('graph_revision') "
                    "FROM unnest(%s::bigint[], %s::bigint[]) AS m(dup, keep) WHERE source_id = m.dup",
                    (list(SOURCES), list(SOURCES.values())))
        moved = cur.rowcount
        for dup, keep in SOURCES.items():
            cur.execute("UPDATE graph_sources SET bibliographic = bibliographic || %s WHERE id = %s",
                        (Jsonb({"alias_of": keys[keep]}), dup))
        have = {(r["a"], r["b"], r["kind"]) for r in pre["relations_before"]}
        added = 0
        for a, b, kind, why in RELATIONS:
            if (a, b, kind) not in have:
                cur.execute("INSERT INTO project_relations (a, b, kind, why) VALUES (%s, %s, %s, %s)", (a, b, kind, why))
                added += 1
        mods = {m["code"]: m for m in pre["modules"]}
        kept = fold(mods)
        cur.execute("UPDATE modules SET spec = %s, cost_eu = %s, cost_low_income = %s, updated_at = NOW() "
                    "WHERE code = %s", (Jsonb(kept["spec"]), kept["cost_eu"], kept["cost_low_income"], KEEP_MODULE))
        for code in GONE_MODULES:
            spec = copy.deepcopy(mods[code]["spec"])
            spec["notes"] = (f"Superseded by {KEEP_MODULE} on {DAY}: the same function on the same project; its "
                             f"content is carried there. Kept for its record. " + (spec.get("notes") or ""))
            cur.execute("UPDATE modules SET spec = %s, updated_at = NOW() WHERE code = %s", (Jsonb(spec), code))
        spec = copy.deepcopy(mods[SHARED]["spec"])
        spec["notes"] = spec["notes"].replace("water-storage-telemetry-node", KEEP_MODULE)
        cur.execute("UPDATE modules SET spec = %s, updated_at = NOW() WHERE code = %s", (Jsonb(spec), SHARED))
        for code, project in LINKS.items():
            cur.execute("UPDATE modules SET projects = %s, updated_at = NOW() WHERE code = %s",
                        (Jsonb([project]), code))
        print(f"assessments moved {moved}, aliases {len(SOURCES)}, relations added {added}, "
              f"module {KEEP_MODULE} cost {kept['cost_eu']}/{kept['cost_low_income']}, "
              f"superseded {list(GONE_MODULES)}, linked {LINKS}", file=sys.stderr)
        if not write:
            conn.rollback()
            print("dry run: rolled back; merges not called", file=sys.stderr)
            return
    conn.commit()
    for dup, keep, why in MERGES:
        r = post(f"/projects/{dup}/merge", {"into": keep, "note": f"duplicate: {why}; legacy audit {DAY}"})
        print("merged", r, file=sys.stderr)


def rollback(conn, path):
    pre = json.load(open(path))
    with conn.cursor() as cur:
        for a in pre["assessments"]:
            cur.execute("UPDATE graph_assessments SET source_id = %s, revision = nextval('graph_revision') "
                        "WHERE id = %s AND source_id IS DISTINCT FROM %s", (a["source_id"], a["id"], a["source_id"]))
        for s in pre["sources"]:
            cur.execute("UPDATE graph_sources SET bibliographic = %s WHERE id = %s", (Jsonb(s["bibliographic"]), s["id"]))
        have = {(r["a"], r["b"], r["kind"]) for r in pre["relations_before"]}
        for a, b, kind, _ in RELATIONS:
            if (a, b, kind) not in have:
                cur.execute("DELETE FROM project_relations WHERE a = %s AND b = %s AND kind = %s", (a, b, kind))
        for p in pre["projects"]:
            r = p["row"]
            cols = [c for c in r if c != "id"]
            cur.execute(f"UPDATE projects p SET ({', '.join(cols)}) = "
                        f"(SELECT {', '.join('x.' + c for c in cols)} FROM jsonb_populate_record(NULL::projects, %s) x) "
                        f"WHERE p.id = %s", (Jsonb(r), r["id"]))
        cur.execute("DELETE FROM project_categories WHERE project_id = ANY(%s)", (PROJECTS,))
        for c in pre["project_categories"]:
            cols = list(c["row"])
            cur.execute(f"INSERT INTO project_categories ({', '.join(cols)}) SELECT {', '.join('x.' + k for k in cols)} "
                        f"FROM jsonb_populate_record(NULL::project_categories, %s) x", (Jsonb(c["row"]),))
        cur.execute("DELETE FROM project_relations WHERE a = ANY(%s) OR b = ANY(%s)", (PROJECTS, PROJECTS))
        for r in pre["project_relations"]:
            cols = list(r["row"])
            cur.execute(f"INSERT INTO project_relations ({', '.join(cols)}) SELECT {', '.join('x.' + k for k in cols)} "
                        f"FROM jsonb_populate_record(NULL::project_relations, %s) x", (Jsonb(r["row"]),))
        for q in pre["questions"]:
            cur.execute("UPDATE questions SET project_id = %s, status = %s WHERE id = %s",
                        (q["project_id"], q["status"], q["id"]))
        for j in pre["jobs"]:
            cur.execute("UPDATE jobs SET status = %s, error = %s, completed_at = %s, lease_until = %s WHERE id = %s",
                        (j["status"], j["error"], j["completed_at"], j["lease_until"], j["id"]))
        for dup, keep, _ in MERGES:  # the merge decision stays as history, with its undoing beside it
            cur.execute("INSERT INTO decisions (project_id, decision, rationale, author, policy_revision) "
                        "SELECT project_id, 'unmerge', %s, author, policy_revision FROM decisions "
                        "WHERE project_id = %s AND decision = 'merge' ORDER BY id DESC LIMIT 1",
                        (f"merge into #{keep} rolled back", dup))
        for m in pre["modules"]:
            cur.execute("UPDATE modules SET maturity = %s, cost_eu = %s, cost_low_income = %s, projects = %s, "
                        "spec = %s, updated_at = NOW() WHERE code = %s",
                        (m["maturity"], m["cost_eu"], m["cost_low_income"], Jsonb(m["projects"]), Jsonb(m["spec"]),
                         m["code"]))
    conn.commit()
    print("rolled back: sources, relations, projects, questions, jobs, modules", file=sys.stderr)


with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
    if "--rollback" in sys.argv:
        rollback(conn, sys.argv[sys.argv.index("--rollback") + 1])
    else:
        apply(conn, "--apply" in sys.argv)
