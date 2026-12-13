"""Validate apply_qa's payload with the running API's own models, before
anything is posted. Run inside the API container:

    docker exec -i ac-api python -c "$(cat validate_api.py)" < OUT/payload.json
"""
import json
import sys

import graph
import main

p = json.load(sys.stdin)
bad = []
for u in p["updates"]:
    try:
        graph.GraphUpdate.model_validate(u)
    except Exception as exc:  # noqa: BLE001  (every refusal is reported)
        bad.append(f"{u.get('summary')}: {exc}")
try:
    main.LibraryTasksIn.model_validate({"tasks": p["tasks"], "decided_by": p["decided_by"]})
except Exception as exc:  # noqa: BLE001
    bad.append(f"tasks: {exc}")
print(f"validated {len(p['updates'])} updates and {len(p['tasks'])} tasks:",
      "refused" if bad else "none refused")
for b in bad:
    print(" -", b[:800])
sys.exit(1 if bad else 0)
