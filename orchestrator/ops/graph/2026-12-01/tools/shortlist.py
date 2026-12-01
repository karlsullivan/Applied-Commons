"""Build farm-shortlist.csv from the update files (one row per design)."""
import json, csv, sys
proj = {p["name"]: p for p in json.load(open("projects.json"))}
rows = []
for f, area in (("water.json", "Water"), ("sanitation.json", "Sanitation"), ("energy.json", "Energy & related"), ("shelter.json", "Shelter & indoor air"), ("food_production.json", "Food production"), ("food_storage.json", "Food storage"), ("workshop.json", "Workshop & fabrication"), ("communications.json", "Communications"), ("health_safety.json", "Health & home safety"), ("transport.json", "Transport & farm power")):
    u = json.load(open(f))["update"]
    capn = {}
    for g in ("water.json", "sanitation.json", "energy.json", "shelter.json", "food_production.json", "food_storage.json", "workshop.json", "communications.json", "health_safety.json", "transport.json"):
        capn.update({c["code"]: c["name"] for c in json.load(open(g))["update"]["capabilities"]})
    sup = {a["subject"]: a["value"] for a in u["assessments"] if a["attribute"] == "evidence_maturity"}
    for i in u["implementations"]:
        p = proj.get(i.get("project", ""), {}); c = i.get("comparison", {})
        rows.append({"area": area, "capability": capn.get(i["capability"], i["capability"].replace("@cap:", "")), "design": i["name"],
            "catalogue project": i.get("project", ""), "catalogue status": p.get("status", "") if i.get("project") else "not in catalogue",
            "climates": p.get("climates", ""), "bootstrap": i["bootstrap_level"], "evidence (claimed)": i["evidence_maturity"],
            "evidence (sourced)": sup.get(i["code"], "E0 (no external source)"), "pathway": i["pathway"], "licence": i["licence_class"],
            "safety-critical": "yes" if i.get("safety_critical") else "", "capital": c.get("capital", ""), "skills": c.get("skills", ""),
            "field history": c.get("field_history", ""), "code": i["code"]})
w = csv.DictWriter(open("farm-shortlist.csv", "w", newline="", encoding="utf-8"), fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), "rows")
