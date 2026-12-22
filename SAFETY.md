# Safety

Treat published designs, software, and results as experimental unless their suitability for a specific use has been demonstrated. A successful test is evidence only for the conditions tested.

## Before and during experiments

- Identify hazards, required expertise, controls, and stop conditions before starting.
- Consider chemicals, heat, pressure, electricity, moving parts, emissions, waste, and the test environment as applicable.
- Use suitable facilities and competent supervision. Do not proceed when hazards or controls are unclear.
- Record incidents, unexpected behaviour, failures, and changes to the method. Stop when conditions exceed the planned limits.
- Report validation limits alongside results so others can judge whether replication is appropriate.

## MineDetector and safety-critical work

MineDetector is incubation-only. Keep experiments to controlled settings using inert, non-hazardous surrogates. Do not handle suspected mines or unexploded ordnance, or use experimental systems in suspected hazardous areas.

Experimental detections, maps, and negative results must not be used to declare land safe, guide clearance, or support operational safety decisions. Real-world use requires appropriate specialist validation and engagement with qualified humanitarian mine-action organisations. Bench results alone do not establish field readiness.

## Risk matrix

A capability or a technology can carry a risk rating: a severity, a likelihood, and the class their product gives. The question is the same for both, and is asked of the record as it stands: if what the record says is wrong, or is done as it says by a competent person, what is the worst credible harm, and how likely is it?

| | L1 Remote | L2 Unlikely | L3 Possible | L4 Likely |
|---|---|---|---|---|
| **S4 Critical**: death or life-threatening harm | medium | high | high | high |
| **S3 Serious**: permanent injury, serious illness, or harm to several people | low | medium | high | high |
| **S2 Moderate**: injury or illness that needs treatment, with full recovery | low | medium | medium | high |
| **S1 Minor**: first aid or brief discomfort | low | low | low | medium |

Likelihood: remote needs several failures at once or gross misuse, or the work is done to codes by qualified people or with bought certified equipment; unlikely, one lapse could lead to it with a warning or a barrier in between; possible, one ordinary lapse leads to it, or people act directly on what the record says or build it themselves with no outside check; likely, it is expected at some point in normal use unless specific controls are kept working.

What is rated at each level:

- **Capability**: the hazards of its kind of work. A capability is a scope, so its rating is about what its definition states.
- **Technology**: its own hazards and operating conditions.
- **Engineering design**: the pack's own risk assessment, with its controls.
- **Installation**: where it stands, by whoever builds and runs it. Applied Commons does not rate installations.

High is the safety-critical class: the record is independently reviewed before it is approved, and the maintainer decides. Medium is reviewed once and its hazards recorded. Low is an ordinary record.

A rating is two assessments on the record (`risk.severity`, `risk.likelihood`), each with its reason. The record's rating is the maintainer's latest; a reviewer who would rate it higher says so in the review. The scales are in the graph export under `scales.risk` (`orchestrator/app/graph.py`).

## Reporting a concern

Raise a repository issue describing the affected material, observed problem, and known limitations, without publishing sensitive locations or hazardous operational detail. If public reporting would create risk, contact a maintainer privately through an available contact channel. Pause affected work until the concern is understood and controls are reviewed.
