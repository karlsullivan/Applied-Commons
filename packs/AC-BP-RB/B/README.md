# AC-BP-RB revision B: timber raised bed

A bed without a bottom: two courses of treated deck board on inside posts, 290 mm high, standing on a gravel strip. A dimpled membrane keeps the soil off the timber. One galvanised rod ties the long sides together under the soil. Every board can be replaced from outside.

**Draft. Not built, not independently reviewed, not released. Do not build from it yet.**

| | |
|---|---|
| Outside | 2230 x 1171 x 290 mm |
| Growing area | 2.42 m2, reached from both long sides |
| Soil | 260 mm in the bed, over 200 mm of loosened soil: 0.62 m3 to fill it, 0.72 m3 with settling |
| Weight | about 32 kg empty; about 1270 kg of wet soil |
| Materials | 70.10 EUR priced for the box; 66.60 EUR more if all the soil is bought in bags; 3 items have no price yet |

Do you need one? If the soil drains and can be dug, permanent beds loosened with a fork or broadfork grow the same crops without a box: `design-basis.md`, When to build it.

- What it does and why: `design-basis.md`
- Drawing and model: `design/drawings/RB-001-general-arrangement.svg`, `design/model.json`
- Calculations: `engineering/calculations/results.md`
- Buy and cut: `materials/procurement.md`, `materials/bom.csv`, `materials/cut-list.csv`
- Build: `construction/instructions.md`
- Test: `commissioning/acceptance-tests.md`
- Use and care: `operation/operating-guide.md`, `operation/maintenance.md`
- Risks and review: `engineering/risk-assessment.md`, `engineering/review.md`

After changing `design/parameters.json`:

    python3 tools/model.py . --write
    python3 engineering/calculations/calc.py
    python3 tools/figures.py .
