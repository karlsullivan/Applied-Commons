"""Held research tasks released first (maintainer's decision 2026-12-14: the
held tasks stay in Stage 5, but those that block safety decisions, the
reference production chains (timber, workshop, soil-based food) or
engineering preparation go first). A released task is activated and, where
its evidence line was the generic one, given evidence requirements of its
own, so AC's admission rule lets it run. Dependencies, quotas and the bridge
limits still apply. The pre-state goes to stdout; --rollback FILE restores it.
Runs inside the ac-api container:

    docker exec -i -w /app ac-api python - [--apply] < task_release.py > pre.json
"""
import json
import os
import sys

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

DAY = "2026-12-14"
SAFETY, CHAIN, PACK = "safety decision", "reference production chain", "engineering preparation"

# key: (why, evidence or None to keep the task's own)
RELEASE = {
    "map:CM-AIR:AIR-R1": (SAFETY, None),
    "map:CM-AIR:AIR-R2": (SAFETY, None),
    "map:CM-HOMESAFETY:HS-R1": (SAFETY, None),
    "map:CM-HOMESAFETY:HS-R2": (SAFETY, None),
    "map:CM-HEALTH:HC-R2": (SAFETY,
        "Storage conditions from the product information of common chronic medicines and vaccines (SmPC "
        "section 6.4 or the label), cited by product; national medicines agency or pharmacy guidance on how "
        "much a household may hold, cited with section."),
    "map:CM-ELECTRIC:EL-R4": (SAFETY,
        "Battery manufacturers' datasheets for LiFePO4 and lead-acid cells (charge and storage temperature "
        "limits), cited with page; the ventilation and fire-separation clauses of EN IEC 62485-2 or NFPA 855 "
        "for stationary batteries, cited with clause."),
    "map:CM-PRESERVE:PR-R5": (SAFETY,
        "USDA Complete Guide to Home Canning (2015) and National Center for Home Food Preservation tested "
        "procedures for the basket's foods, cited by guide and page; the pressure-canner gauge check interval "
        "from the same sources."),
    "map:CM-WATER:QA1": (SAFETY,
        "WHO Guidelines for Drinking-water Quality (4th edition with addenda) and WHO domestic water quantity "
        "guidance (2020), with tables cited; EU Drinking Water Directive 2020/2184 parameters where treatment "
        "is needed, cited by annex."),
    "map:CM-SANITATION:QA1": (SAFETY,
        "WHO Guidelines on Sanitation and Health (2018) and WHO guidelines for the safe use of excreta (2006, "
        "volume 4), with the tables for storage time and pathogen reduction cited; users per toilet from the "
        "Sphere Handbook (2018), cited with standard number."),
    "map:CM-TIMBER:QA1": (CHAIN,
        "Moisture content targets per end use from the Wood Handbook (FPL, chapter 13) or EN 942, cited with "
        "table; log-to-sawn-timber yield and reject rates from published small-sawmill studies, cited with "
        "table; each value with its basis."),
    "map:CM-WORKSHOP:QA1": (CHAIN,
        "Published repair records from rural workshops or repair cafes (job counts, success rates, lead "
        "times), cited with table; for conformity, the product standard or manufacturer tolerance for each "
        "part class in the basket, cited with clause."),
    "map:CM-SOIL:SOIL-R2": (CHAIN,
        "Estonian or Nordic-Baltic extension guidance on soil sampling (depth, interval) and on interpreting "
        "pH and nutrients per crop, cited with section; accredited soil laboratories in Estonia from the "
        "accreditation body's register."),
    "map:CM-SOIL:SOIL-R3": (CHAIN,
        "Contaminant limits for compost and digestate from EU Fertilising Products Regulation 2019/1009 "
        "(component material categories 3 and 5) and national manure rules, cited with annex; published "
        "nutrient analyses of compost, manure and crop residues, cited with table."),
    "map:CM-SOIL:QA1": (CHAIN,
        "Soil indicator methods and interpretation ranges (pH, organic matter, available P and K, cover, "
        "infiltration) from extension or national guidance for temperate and cold climates, cited with table; "
        "a nutrient-balance method from a published guide, cited with section."),
    "map:CM-FOOD:QA1": (CHAIN,
        "Nordic Nutrition Recommendations 2023 reference intakes, cited with table; harvest-to-plate losses "
        "for cold-climate crops from FAO or peer-reviewed loss studies, cited with table."),
    "map:CM-FOOD:QA2": (CHAIN,
        "Published definitions and methods of household or regional food self-sufficiency (share of energy or "
        "of the basket), cited with method section; trial data comparing unheated cover with open field in "
        "Nordic or Baltic climates, cited with table."),
    "map:CM-FOOD:FD-R3": (PACK,
        "Council Directives 98/58/EC and 1999/74/EC, the Estonian animal protection rules and Agriculture and "
        "Food Board guidance for small flocks, cited by article; space, feed and water figures for small "
        "laying flocks from extension guidance, cited with table."),
}


with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
    with conn.cursor() as cur:
        if "--rollback" in sys.argv:
            pre = json.load(open(sys.argv[sys.argv.index("--rollback") + 1]))
            for t in pre:
                cur.execute("UPDATE library_tasks SET detail = %s WHERE key = %s", (Jsonb(t["detail"]), t["key"]))
            conn.commit()
            print(f"restored {len(pre)} tasks", file=sys.stderr)
            sys.exit(0)
        cur.execute("SELECT key, status, detail FROM library_tasks WHERE key = ANY(%s) ORDER BY key", (list(RELEASE),))
        rows = cur.fetchall()
        missing = sorted(set(RELEASE) - {r["key"] for r in rows})
        bad = [r["key"] for r in rows if r["status"] != "open" or r["detail"].get("active") is not False]
        if missing or bad:
            print("PROBLEMS: missing", missing, "| not open and held", bad, file=sys.stderr)
            sys.exit(1)
        print(json.dumps([{"key": r["key"], "detail": r["detail"]} for r in rows]), flush=True)
        for r in rows:
            why, evidence = RELEASE[r["key"]]
            d = dict(r["detail"])
            held = d.pop("held", None)
            d.update(active=True, released=f"{DAY}, maintainer's decision: blocks a {why} (was {held!r})")
            if evidence:
                d.update(evidence=evidence, evidence_generic=False)
            elif d.get("evidence_generic"):
                print("PROBLEMS:", r["key"], "has generic evidence and none given", file=sys.stderr)
                sys.exit(1)
            cur.execute("UPDATE library_tasks SET detail = %s WHERE key = %s", (Jsonb(d), r["key"]))
        print(f"released {len(rows)}: {sorted(RELEASE)}", file=sys.stderr)
        if "--apply" in sys.argv:
            conn.commit()
        else:
            conn.rollback()
            print("dry run: rolled back", file=sys.stderr)
