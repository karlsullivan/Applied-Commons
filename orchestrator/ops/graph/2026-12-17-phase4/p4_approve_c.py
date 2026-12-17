"""Third batch for p4_approve.py: health-medicines-access (graph review 121,
approve), renamed by the maintainer on 2026-12-17 to "Keep essential
medicines safe and in date" (the old name started with "Obtain").

    p4_approve_c.py API OUT/ [--apply] [--show]
    p4_approve_c.py --rollback OUT/ API"""
import importlib.util
import os
import sys

spec = importlib.util.spec_from_file_location(
    "pa", os.path.join(os.path.dirname(os.path.abspath(__file__)), "p4_approve.py"))
pa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pa)

CODE = "health-medicines-access"
NAME = "Keep essential medicines safe and in date"
OLD = "Obtain and keep essential medicines safely"

pa.APPROVE = {CODE: 121}
pa.REWORD = {
    (121, "Heat/freezing can silently degrade"): "Heat or freezing can spoil a medicine before its "
        "expiry date without any visible change, so it may be weaker or harmful; the expiry date "
        "holds only under the stated storage conditions (21 CFR 211.137).",
    (121, "Refrigerated or cold-chain items"): "Refrigerated medicines such as insulin are lost "
        "in a power cut unless there is a plan to keep them cold.",
    (121, "Buying medicines online"): "Medicines bought online or from unofficial or overseas "
        "sellers may be counterfeit or unregulated.",
    (121, "Children can be poisoned"): "Children poisoned by medicines within reach, including in "
        "bags and fridges: store them high and locked, with child-resistant closures.",
}
pa.SCOPE = pa.SCOPE + f" Renamed by the maintainer on 2026-12-17 from '{OLD}' to '{NAME}'."

_record = pa.cap_record


def _renamed(c):
    rec = _record(c)
    if rec.get("code") == CODE:
        rec["name"] = NAME
        rec["description"] = rec["description"].replace("obtained lawfully from pharmacies",
                                                        "bought lawfully from pharmacies")
    return rec


if __name__ == "__main__":
    if sys.argv[1] != "--rollback":  # rollback restores the old record as it was
        pa.cap_record = _renamed
    sys.exit(pa.main(sys.argv))
