"""Library links, closeout phase 2 (maintainer decision 2026-12-18): the
name-matched technology links and the six pack-cited links confirmed; links
to a superseded technology moved to its successor; links that hold the
content of a retired capability moved to the technology of that code. A link
is moved by confirming a new link and rejecting the old one with a note, so
the record of the old mapping is kept. Runs inside the ac-api container:

    docker exec -i -w /app ac-api python - [--apply] < c2b_library.py
    docker exec -i -w /app ac-api python - --rollback < c2b_library.py

--apply prints the links' earlier state on its STATE line; keep it. Rollback
reads it from /tmp/c2b_library.json in the container (docker cp it back in
if the container was recreated)."""
import json
import os
import sys

import psycopg
from psycopg.rows import dict_row

BY = "maintainer (decision 2026-12-18, closeout phase 2 library mappings; applied by Claude Code)"
STATE = "/tmp/c2b_library.json"
PACK_CITED = (553, 554, 555, 556, 557, 558)
# Links to the superseded machining technologies: link id -> successor, or None
# where no technology exists yet (drills, shapers and grinders follow later).
SUPERSEDED = {
    435: "ws-lathe-cnc", 434: "ws-milling-cnc",
    460: "ws-lathe-manual", 475: "ws-lathe-manual",
    468: "ws-lathe", 469: "ws-lathe", 470: "ws-lathe", 471: "ws-lathe", 472: "ws-lathe",
    473: "ws-lathe", 474: "ws-lathe",
    461: "ws-milling", 463: "ws-milling", 466: "ws-milling", 467: "ws-milling",
    458: None, 462: None, 476: None,
}
# Links on a capability that hold the content of a retired capability code.
RETIRED = {**{i: "mech-electric-motors" for i in range(411, 422)},
           422: "farm-shared-power-modules", 423: "farm-shared-power-modules",
           424: "trans-electric-drive-control", 425: "elec-energy-management"}

rollback = "--rollback" in sys.argv
apply = "--apply" in sys.argv
with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
    with conn.cursor() as cur:
        if rollback:
            state = json.load(open(STATE))
            cur.execute("DELETE FROM library_links WHERE id = ANY(%s)", (state["created"],))
            for row in state["before"]:
                cur.execute("UPDATE library_links SET status = %s, note = %s, decided_by = %s, "
                            "decided_at = %s WHERE id = %s",
                            (row["status"], row["note"], row["decided_by"], row["decided_at"],
                             row["id"]))
            conn.commit()
            print("rollback: deleted", len(state["created"]), "restored", len(state["before"]))
            sys.exit(0)
        cur.execute(
            "SELECT l.*, i.code AS impl_code, i.status AS impl_status FROM library_links l "
            "LEFT JOIN implementations i ON l.target_type = 'implementation' AND i.id = l.target_id "
            "WHERE l.status = 'candidate'")
        cand = {r["id"]: r for r in cur.fetchall()}
        cur.execute("SELECT id, code FROM implementations WHERE status <> 'rejected'")
        live = {r["code"]: r["id"] for r in cur.fetchall()}
        name = [i for i, r in cand.items() if r["basis"].startswith("Item name matches")
                and r["impl_status"] not in (None, "rejected")]
        problems = [f"link {i} is not a candidate" for i in
                    list(PACK_CITED) + list(SUPERSEDED) + list(RETIRED) if i not in cand]
        problems += [f"link {i} does not point at a rejected technology" for i in SUPERSEDED
                     if i in cand and cand[i]["impl_status"] != "rejected"]
        problems += [f"link {i} basis is not a retired capability's content" for i in RETIRED
                     if i in cand and not cand[i]["basis"].startswith("holds the content of")]
        problems += [f"no live technology {c}" for c in
                     set(SUPERSEDED.values()) | set(RETIRED.values()) if c and c not in live]
        left = [i for i, r in cand.items() if r["impl_status"] == "rejected" and i not in SUPERSEDED]
        problems += [f"link {i} points at a rejected technology and is not handled" for i in left]
        print("confirm name-matched", len(name), "| pack-cited", len(PACK_CITED),
              "| superseded moves", sum(1 for v in SUPERSEDED.values() if v),
              "| superseded, no successor", sum(1 for v in SUPERSEDED.values() if not v),
              "| retired moves", len(RETIRED))
        if problems:
            print("PROBLEMS:", *problems, sep="\n - ")
            sys.exit(1)
        touched = name + list(PACK_CITED) + list(SUPERSEDED) + list(RETIRED)
        before = [{k: (str(cand[i][k]) if k == "decided_at" and cand[i][k] else cand[i][k])
                   for k in ("id", "status", "note", "decided_by", "decided_at")} for i in touched]
        created = []

        def decide(link_id, status, note):
            cur.execute("UPDATE library_links SET status = %s, note = %s, decided_by = %s, "
                        "decided_at = NOW() WHERE id = %s", (status, note, BY, link_id))

        def move(link_id, to, why):
            old = cand[link_id]
            cur.execute(
                "INSERT INTO library_links (record_id, target_type, target_id, basis, status, "
                "note, decided_by, decided_at) VALUES (%s, 'implementation', %s, %s, 'confirmed', "
                "%s, %s, NOW()) ON CONFLICT (record_id, target_type, target_id) DO NOTHING "
                "RETURNING id",
                (old["record_id"], live[to], f"{old['basis']} Moved to {to}: {why}.",
                 f"Moved from link {link_id} (closeout phase 2, 2026-12-18).", BY))
            r = cur.fetchone()
            if r:
                created.append(r["id"])
            decide(link_id, "rejected", f"Moved to technology {to}: {why} (2026-12-18).")

        if apply:
            for i in name:
                decide(i, "confirmed", "Name match confirmed by the maintainer (2026-12-18).")
            for i in PACK_CITED:
                decide(i, "confirmed", (cand[i]["note"] or "") +
                       " Confirmed by the maintainer (2026-12-18).")
            for i, to in SUPERSEDED.items():
                old = cand[i]["impl_code"]
                if to:
                    move(i, to, f"{old} was superseded by the lathe and mill split")
                else:
                    decide(i, "rejected", f"{old} was superseded (lathe and mill split, "
                           "2026-12-18); no technology for this machine yet: drills, shapers "
                           "and grinders follow later (maintainer decision 2026-12-17).")
            for i, to in RETIRED.items():
                move(i, to, "the record holds the content of that code, now a technology")
            json.dump({"before": before, "created": created}, open(STATE, "w"))
            conn.commit()
            print("STATE", json.dumps({"before": before, "created": created}))
        print("created", len(created), created[:5], "...")
        cur.execute("SELECT status, target_type, count(*) FROM library_links GROUP BY 1, 2 "
                    "ORDER BY 1, 2")
        print([(r["status"], r["target_type"], r["count"]) for r in cur.fetchall()])
