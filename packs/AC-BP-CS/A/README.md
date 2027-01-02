# AC-BP-CS revision A: crosscut sled

A table-saw crosscut sled: runners in the mitre slots, a fence squared by the
five-cut method, a two-bracket hold-down guard, and two length stops. Written
by an AI engineering run for independent review; **draft, not build-ready**.

- Design basis: `design-basis.md`
- Drawings and CAD: `design/` (parametric model `design/model.json`, tool `tools/model.py`)
- Calculations: `engineering/calculations/` (accalc v3; results in `results.md`)
- Build: `construction/instructions.md`; use: `operation/operating-guide.md`
- Tests before release: `commissioning/acceptance-tests.md` (T1 to T8)
- Risk assessment: `engineering/risk-assessment.md`; review record: `engineering/review.md`

Regenerate everything derived from the parameters:

    python3 tools/model.py . --write
    python3 engineering/calculations/calc.py
    python3 tools/figures.py .

Safety-critical under ws-stationary-sawing: no build until the independent
review is recorded and the maintainer releases the design. Licences: `LICENSE.md`.
