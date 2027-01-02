# AC-BP-PM revision B: paving slab mould

A plywood mould for two slabs of 400 x 400 x 50 mm and a small test bar. Wooden wedges hold its walls: knock them out, take the walls away and slide the slabs apart. Four moulds come out of one sheet and give eight slabs a day, 1.3 m2 of path. The concrete is tamped by hand.

**Draft. Not built, not independently reviewed, not released.**

| | |
|---|---|
| Slab | 400 x 400 x 50 mm, 19 kg, 6.25 to the square metre |
| For | feet and wheelbarrows. Not for cars or tractors |
| Mould | 960 x 564 x 113 mm; 12.5 kg empty, 52 kg full |
| Materials | 207.90 EUR for four moulds, and a bag of cement for the first eight slabs; edge paint, oil, plastic sheet, sand and stone have no price yet |
| Cement for a slab | 1.61 EUR. A plain grey slab of this size costs 8.00 EUR in the shop read |
| Time | a day in the mould, 7 days damp, 28 days before use |

- What it does and why: `design-basis.md`
- Drawing and model: `design/drawings/PM-001-general-arrangement.svg`, `design/model.json`
- Calculations: `engineering/calculations/results.md`
- Buy and cut: `materials/procurement.md`, `materials/bom.csv`, `materials/cut-list.csv`, `materials/stock-plan.csv`
- Build: `construction/instructions.md`
- Cast, cure and lay: `operation/operating-guide.md`
- Test: `commissioning/acceptance-tests.md`
- Care: `operation/maintenance.md`
- Risks and review: `engineering/risk-assessment.md`, `engineering/review.md`

After changing `design/parameters.json`:

    python3 tools/model.py . --write
    python3 engineering/calculations/calc.py
    python3 tools/figures.py .
