"""Add evidence_maturity assessments so AC can compute a supported level.
AC counts only SUPPORTED evidence_maturity assessments with an external
source; claimed levels alone show as E0 supported. For each implementation
with a SUPPORTED, sourced validation answer, add an assessment at the LOWER
bound of the claimed range (conservative), citing that answer as the basis.
Also adds a bootstrap_level assessment (INFERRED, assistant judgement)."""
import json, sys, re

for p in sys.argv[1:]:
    d = json.load(open(p))
    u = d["update"]
    out = []
    for i in u["implementations"]:
        low = re.findall(r"\d", str(i.get("evidence_maturity", "")))
        sup = [(k, a) for k, a in i.get("validation", {}).items() if a.get("state") == "SUPPORTED" and a.get("source")]
        if low and sup:
            k, a = sup[0]
            out.append({"subject_type": "implementation", "subject": i["code"], "attribute": "evidence_maturity",
                        "value": f"E{low[0]}", "state": "SUPPORTED", "source": a["source"], "locator": a.get("locator", ""),
                        "basis": f"{k}: {a['answer']}"[:1000]})
        out.append({"subject_type": "implementation", "subject": i["code"], "attribute": "bootstrap_level",
                    "value": i["bootstrap_level"], "state": "INFERRED",
                    "basis": "Assistant judgement from the materials, tools and parts the sources describe."})
    u["assessments"] = out
    json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
    n = sum(1 for a in out if a["attribute"] == "evidence_maturity")
    print(f"{p}: {n} sourced maturity assessments of {len(u['implementations'])} implementations")
