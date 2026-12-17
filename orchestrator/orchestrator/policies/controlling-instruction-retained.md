# Applied Commons — retained from earlier programmes (agreed 2026-12-15)

Companion to controlling-instruction.md (2026-12-15). Where the two conflict, the instruction wins, except the architecture below, which governs both.

## Architecture (maintainer, 2026-12-17)

- Needs determine the capabilities required to satisfy them. Capability maps describe the relationships, dependencies and interactions between those capabilities.
- Technologies establish capabilities. Engineering develops reproducible designs that realise those technologies.
- Research establishes the evidence for needs, capabilities and their criteria; discovers, evaluates, documents and improves technologies; and resolves the technical questions necessary to undertake engineering.
- Physical validation establishes whether the resulting technology delivers the intended capability.
- All other Applied Commons structures shall support this architecture rather than compete with it.

Applied the same day:

- The modular set (stage 2 of 2026-10-07: interface standards, modules, systems, roadmap) folds into the graph. A module is published as a part of the designs its source projects carry, filed under the capability most of them provide; a module no design realises, or one drafted around a design it is not part of, is retired from publication and kept in AC. Systems stay unpublished until phase 7 takes up designs that combine others (instruction §16). Approved interface standards are conventions designs follow (instruction §17) and list the designs that follow them; capability gaps and the maps' validation plans replace the roadmap, which was rejected. module-synthesis, system-design and roadmap-revision are paused.
- Research jobs are keyed to capabilities and technologies; need briefs are history.
- Validation results, AC's own or anyone's, enter as sourced assessments on the design and its technology.

## Maintainer decisions, 2026-12-17

- Database architecture correction (database-architecture-correction.md, from a review of the schema and API at 587310e): added as phase 8, the last phase of the plan, after productive-system integration (phase 7).

## Maintainer decisions, 2026-12-15

- Means-of-production library: re-import into canonical records (instruction §5). Keep the v0.4 package and its staged library tables as history for a limited time, flagged for deletion; delete once the canonical import is verified, with the maintainer's OK.
- Priority projects (aquaponics, vertical farming, PAROL6, WikiHouse, Maslow CNC, FarmBot): claim-first priority dropped; they stay research subjects. The priority existed to move AC away from software.
- Standards: a brief monthly fit review and a deeper annual audit. AC-specific specifications only where §17 allows.

## Standing rules retained

- PlantScope keeps scheduling priority over AC; AC research must not compromise shared infrastructure.
- Implementations are external and report against pack acceptance tests; AC does no site-specific modelling, planning or economics; no location below country level in public material.
- Licences: AC software GPL-3.0-or-later, hardware CERN-OHL-S-2.0, documentation CC BY-SA 4.0. Non-commercial material is published marked as such; build on it sparingly, derivatives keep the non-commercial licence, and it is never combined with share-alike parts. No-derivatives and unknown licences: never copied or built on.
- Writing software is the lowest priority; knowledge capture (including the seven knowledge projects) is exempt. Robotics stays in scope.
- Engineering packs hold designs, BOMs and instructions in-house; research may link out.
- No certification claims; AC does not follow certification schemes.
- Prices in EUR.
- Merges keep unique knowledge, evidence and identifiers recoverable. A missing relationship is better than a wrong one.
- Safety-critical and medical records need an independent check; nobody reviews their own work.
- Research quota stays at 10 concurrent tasks until reassessed from measured reliability and consumption.
- Broad autonomous content generation stays suspended (candidate discovery and assessment paused by default).

## Text carried from the 2026-12-13 programme (old section numbers)

Placement: old §16 → instruction §12; §17 → §6 comparison tables; §20 and §21 → §8 and §19; §23 → §19; §25 → §13; §26 → design scale under §7; §28, §30, §31 → §7 and §18 (validation records); §40 → §16 and §23; §10 → format for §16 productive systems.

## 16. Assess established solutions before designing new ones

For each capability or process step, record the credible implementation routes.

Consider:

1. Existing assets and methods.
2. Repair and restoration.
3. Shared or hired equipment.
4. Contracted productive services.
5. Commercial equipment.
6. Established documented designs.
7. Adaptation of existing designs.
8. New engineering development.

This is an assessment order, not an absolute preference hierarchy.

Selecting a route for a particular site is the implementation's decision.


## 17. Technology comparison

Use consistent assessment criteria.

| Criterion | Considerations |
|---|---|
| Functional suitability | Ability to satisfy the required outcome |
| Productive capacity | Throughput |
| Quality | Output characteristics |
| Capital cost | Acquisition and establishment |
| Operating cost | Labour, energy and consumables |
| Maintainability | Repairs, spares and competencies |
| Availability | Local or external procurement |
| Dependencies | Industrial and infrastructure requirements |
| Safety | Hazards and regulatory constraints |
| Longevity | Operating life and replacement |
| Flexibility | Other productive applications |
| Evidence | Demonstrated performance |
| Economics | Overall value relative to alternatives |

Do not assign unsupported numerical scores or arbitrary rankings.

Where information is insufficient, identify the specific uncertainty preventing a decision.


## 20. Research prioritisation

Prioritise research according to:

| Factor | Priority consideration |
|---|---|
| Safety | Unresolved safety-critical issues |
| Foundational dependency | Number and importance of dependent activities |
| Practical relevance | Applicability to real implementation plans |
| Economic significance | Potential cost savings or productive value |
| Decision uncertainty | Ability to resolve a material decision |
| Reusability | Applicability across multiple systems |
| Evidence availability | Likelihood of obtaining useful evidence |
| Time sensitivity | Seasonal or implementation deadlines |

Novelty shall not independently justify research priority.


## 21. Research task contract

Every significant research task shall establish:

- The question requiring resolution.
- The associated capability or productive process.
- The decision it supports.
- Existing relevant knowledge.
- Missing evidence.
- Required deliverable.
- Evidence quality requirements.
- Dependencies.
- Resource budget.
- Stopping condition.
- Acceptance criteria.

An agent must be able to conclude that:

- Existing knowledge is sufficient.
- The question has been answered.
- Further research has diminishing value.
- The question requires physical testing.
- The evidence is insufficient for a defensible conclusion.
- The task should be escalated for human or specialist review.

An inconclusive but correctly bounded research result is preferable to an unsupported conclusion.


## 23. Research performance measurement

Replace output-volume metrics with decision-oriented metrics.

Track:

- Knowledge gaps resolved.
- Decisions enabled.
- Research results reused.
- Duplicate research prevented.
- Evidence conflicts resolved.
- Safety-critical uncertainties identified.
- Research tasks transferred to physical validation.
- Compute consumption per useful accepted result.
- Research results rejected during QA.

Do not optimise the research system for the number of completed jobs or volume of generated text.


## 25. Build-pack requirements

A build pack shall be a coherent, versioned implementation package.

It must progressively contain the following deliverables as appropriate to its maturity.

| Deliverable | Required content |
|---|---|
| Design basis | Intended use and operating conditions |
| Requirements | Functional and performance requirements |
| Design description | Defined technical configuration |
| Drawings | Dimensioned fabrication and assembly drawings |
| CAD | Editable technical models where appropriate |
| BOM | Quantities, material and component specifications |
| Calculations | Relevant engineering justification |
| Tooling | Equipment required for manufacture |
| Competencies | Required skills and qualifications |
| Procurement | Commercial components and alternatives |
| Fabrication | Sequential construction instructions |
| Assembly | Assembly details and interfaces |
| Quality control | Inspections, tolerances and acceptance checks |
| Safety | Hazards, safeguards and professional review requirements |
| Commissioning | Pre-operational checks and procedures |
| Operation | Operating instructions and limitations |
| Maintenance | Inspection and servicing requirements |
| Economics | Establishment and lifecycle costs |
| Validation | Test procedures and acceptance criteria |

Design drawings, bills of materials and calculations must be internally consistent.

Do not present AI-generated conceptual images as engineering drawings.

Do not generate decorative CAD models that cannot be manufactured or assembled.

The published build pack shall clearly identify missing deliverables and unresolved design assumptions.


## 26. Engineering maturity

Maintain explicit engineering maturity and release states consistent with existing AC evidence classifications.

Distinguish:

- Concept.
- Preliminary design.
- Detailed design.
- Engineering review.
- Prototype candidate.
- Prototype constructed.
- Prototype tested.
- Operational implementation.
- Replicated implementation.

Do not automatically advance maturity because documentation has been generated.

Safety-critical equipment must remain subject to appropriate engineering and competent-person review.


## 28. Establish a practical validation programme

Physical validation shall progressively become the principal source of evidence concerning AC designs.

Implementations are external: Any site that builds an AC design reports against the pack's acceptance tests.

An implementation report records:

- A unique implementation identifier.
- Associated design revision.
- Site context.
- Actual configuration.
- Construction and procurement records.
- Deviations from the reference design.
- Actual costs.
- Test procedures.
- Performance measurements.
- Photographs and other supporting records.
- Operating history.
- Maintenance history.
- Failures and corrective actions.
- Final or interim disposition.


## 30. Validation performance

Validation shall measure actual productive performance rather than merely record successful construction.

Where applicable, measure:

- Productive throughput.
- Output quality.
- Material yield.
- Labour.
- Energy consumption.
- Water consumption.
- Consumables.
- Operating cost.
- Reliability.
- Maintenance burden.
- Downtime.
- Safety performance.
- Seasonal performance.

Compare measured results against the design basis and capability acceptance criteria.

Record unsuccessful outcomes and failures.

Do not remove adverse evidence from public implementation records solely because it reflects poorly on a design.


## 31. Feedback into technical knowledge

Physical validation results shall feed back into:

- Capability acceptance.
- Process parameters.
- Technology comparisons.
- Design revisions.
- Engineering calculations.
- Maintenance requirements.
- Research priorities.

Ensure that lessons learned are reusable across multiple implementations.

Distinguish observations from a single implementation from conclusions supported by repeated independent validation.


## 40. Deterministic quality controls

Extend the existing QA/QC architecture to cover:

- Canonical identifier integrity.
- Referential integrity.
- Duplicate detection.
- Provenance preservation.
- Material and energy balance consistency.
- Unit consistency.
- Design and BOM consistency.
- Evidence maturity transitions.
- Validation record integrity.
- Publication consistency.
- Safety-related release restrictions.

Use deterministic controls wherever practicable.

LLMs may assist with research and semantic assessment but shall not be the sole authority for acceptance decisions.


## 10. Example of the required process representation

### Timber conversion

```text
Standing timber
       |
Harvesting and extraction
       |
      Logs
       |
Primary conversion ---------> Bark, slabs and sawdust
       |
Rough-sawn timber
       |
Seasoning and drying
       |
Stable timber stock
       |
Secondary manufacturing ----> Offcuts and shavings
       |
Finished products
```

Each transformation shall reference relevant:

- Equipment and tools.
- Material properties.
- Labour.
- Energy consumption.
- Productive capacity.
- Yield.
- Quality requirements.
- Economic considerations.
- Alternative implementation routes.
- Safety requirements.

Co-products shall be linked to other productive processes where a credible use exists.

Do not assume that every waste stream has economic value or that every circular material pathway is beneficial.


