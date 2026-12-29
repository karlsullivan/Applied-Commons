# SPDX-License-Identifier: GPL-3.0-or-later
"""Stock: cutting lengths and sheets from what is bought, and pricing what a pack needs."""
import math

from .method import method

HISTORY_3 = ("1 (2026-12-28): lifted and generalised from the AC-BP-WB revision B stock plan",)
STATUS_3 = "implemented; checked against its worked example; not independently reviewed"


@method(basis="first-fit decreasing: pieces longest first, each into the first stock length it fits, a "
              "kerf after every piece; FFD needs at most 11/9 of the optimum number of lengths plus 6/9 "
              "(Dosa 2007)",
        inputs={"pieces": "list of (id, length mm)", "stock_length": "mm, the length bought",
                "kerf": "mm, saw kerf", "end_trim": "mm, cut off each end of a length"},
        output="{'count': lengths needed, 'boards': [{'pieces': [(id, mm)], 'used': mm, 'offcut': mm}], "
               "'waste': fraction of the bought length not in a piece}",
        assumptions=("every length is sound over its usable length; defects are cut out by hand",),
        limitations=("not an optimum: for a handful of pieces the order can matter; check the plan",),
        status=STATUS_3, history=HISTORY_3)
def cut_lengths(pieces, stock_length, kerf=3.0, end_trim=10.0):
    """Cut a list of pieces from stock lengths (a cutting plan)."""
    usable = stock_length - 2 * end_trim
    boards = []
    for pid, ln in sorted(pieces, key=lambda p: (-p[1], str(p[0]))):
        if ln + kerf > usable:
            raise ValueError("a %s mm piece (%s) does not fit a %s mm length" % (ln, pid, stock_length))
        for b in boards:
            if b["used"] + ln + kerf <= usable:
                b["pieces"].append((pid, ln))
                b["used"] += ln + kerf
                break
        else:
            boards.append({"pieces": [(pid, ln)], "used": ln + kerf})
    for b in boards:
        b["offcut"] = usable - b["used"]
    total = sum(ln for _, ln in pieces)
    return {"count": len(boards), "boards": boards,
            "waste": 1.0 - total / (len(boards) * stock_length) if boards else 0.0}


@method(basis="guillotine shelf packing: panels tallest first, laid left to right in shelves across the "
              "sheet, a new shelf when a panel does not fit the row, a new sheet when no shelf fits; every "
              "cut runs right through, as a panel saw or a track saw makes it",
        inputs={"panels": "list of (id, length mm, width mm, grain) with grain True when the length must run "
                          "along the sheet's length",
                "sheet": "(length mm, width mm)", "kerf": "mm", "trim": "mm, off every sheet edge"},
        output="{'count': sheets, 'sheets': [[(id, x, y, length, width)]], 'yield': fraction of sheet area in panels}",
        limitations=("a heuristic: a hand layout may save a sheet; the pack's drawing shows the plan to cut",),
        status=STATUS_3, history=HISTORY_3)
def sheet_layout(panels, sheet, kerf=3.0, trim=5.0):
    """Lay panels out on sheets for cutting (a sheet cutting plan)."""
    L, W = sheet[0] - 2 * trim, sheet[1] - 2 * trim
    items = []
    for pid, a, b, grain in panels:
        if grain:
            if a > L or b > W:
                raise ValueError("panel %s (%s x %s) does not fit the sheet with its grain along" % (pid, a, b))
            items.append((pid, a, b))
        else:
            long_, short = max(a, b), min(a, b)
            if long_ <= L and short <= W:
                items.append((pid, long_, short))
            elif long_ <= W and short <= L:
                items.append((pid, short, long_))
            else:
                raise ValueError("panel %s (%s x %s) does not fit the sheet" % (pid, a, b))
    items.sort(key=lambda p: (-p[2], -p[1], str(p[0])))
    sheets = []   # each: {"shelves": [[y, height, x_used]], "parts": [...]}
    for pid, a, b in items:
        placed = False
        for s in sheets:
            for shelf in s["shelves"]:
                if b <= shelf[1] and shelf[2] + a <= L:
                    s["parts"].append((pid, trim + shelf[2], trim + shelf[0], a, b))
                    shelf[2] += a + kerf
                    placed = True
                    break
            if placed:
                break
            top = sum(sh[1] + kerf for sh in s["shelves"])
            if top + b <= W:
                s["shelves"].append([top, b, a + kerf])
                s["parts"].append((pid, trim, trim + top, a, b))
                placed = True
                break
        if not placed:
            sheets.append({"shelves": [[0.0, b, a + kerf]], "parts": [(pid, trim, trim, a, b)]})
    area = sum(a * b for _, a, b in items)
    return {"count": len(sheets), "sheets": [s["parts"] for s in sheets],
            "yield": area / (len(sheets) * sheet[0] * sheet[1]) if sheets else 0.0}


@method(basis="arithmetic: the purchase quantity is the requirement rounded up to whole purchase units; "
              "a line total is that quantity times the unit price; a line without a price is reported as "
              "unknown, never priced at zero",
        inputs={"lines": "list of {'item', 'qty' (in purchase units' base unit), 'pack' (units per purchase "
                         "unit, default 1), optional 'purchase_qty'}",
                "prices": "{item: unit price per purchase unit, or None when not known}"},
        output="{'known_total': priced lines' total, 'unknown': items without a price, "
               "'rows': [{'item', 'purchase_qty', 'unit_price', 'total'}]}",
        status=STATUS_3, history=HISTORY_3)
def priced(lines, prices):
    """What the bill of materials costs, and which lines have no price."""
    rows, known, unknown = [], 0.0, []
    for ln in lines:
        q = ln.get("purchase_qty")
        if q is None:
            q = int(math.ceil(round(ln["qty"] / float(ln.get("pack") or 1), 9)))
        p = prices.get(ln["item"])
        if p is None:
            unknown.append(ln["item"])
            rows.append({"item": ln["item"], "purchase_qty": q, "unit_price": None, "total": None})
        else:
            known += q * p
            rows.append({"item": ln["item"], "purchase_qty": q, "unit_price": p, "total": q * p})
    return {"known_total": round(known, 2), "unknown": unknown, "rows": rows}
