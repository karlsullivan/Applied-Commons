# SPDX-License-Identifier: GPL-3.0-or-later
"""The check record every pack writes to results.json."""
from .method import method


@method(basis="AC pack results format (results.json 'checks')",
        inputs={"cid": "check id", "title": "text", "action": "design effect", "resistance": "design resistance (same unit)",
                "unit": "text", "notes": "text"},
        output="dict: id, title, action, resistance, unit, utilisation, pass, notes",
        assumptions=["passes when action / resistance <= 1; a zero or negative resistance fails"])
def check(cid, title, action, resistance, unit, notes=""):
    """One design check: effect against resistance."""
    util = action / resistance if resistance > 0 else float("inf")
    return {"id": cid, "title": title, "action": action, "resistance": resistance,
            "unit": unit, "utilisation": util, "pass": util <= 1.0, "notes": notes}
