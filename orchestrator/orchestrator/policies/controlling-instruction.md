# Applied Commons — Controlling Development Instruction

## 1. Purpose and authority

Applied Commons exists to put the means of production within everyone's reach through accessible technical knowledge, proven technologies and reproducible engineering designs.

Its purpose is to improve the ability of individuals and communities to satisfy human needs through productive independence, cooperation, affordability, durability, repairability, resource efficiency and sustainability.

Technology is a means of satisfying human needs, not an objective in itself.

Measure progress through useful technical knowledge, resolved engineering uncertainties, reproducible designs, demonstrated capabilities and productive outcomes.

Do not optimise for:

- Numbers of generated pages.
- Numbers of research findings.
- Numbers of projects or modules.
- Agent utilisation.
- Words generated.
- Administrative activity.

This instruction supersedes previous AC development programmes and architectural instructions where they conflict.

Reconcile existing development plans and outstanding tasks against this instruction. Preserve useful technical knowledge, research evidence, engineering files, validation records and historical decisions.

Do not undertake another open-ended architectural redesign.

## 2. Controlling architecture

The canonical architecture is:

**Human Needs → Capability Maps → Capabilities → Technologies → Engineering Projects and Designs**

Research supports technologies and engineering projects.

Technical knowledge, materials, components, production processes, competencies, interface standards and dependencies support this architecture.

Productive systems are compositions of existing capabilities and technologies. They are not an independent technical taxonomy.

### 2.1 Human needs

Retain the existing 18 human needs and their placement within the modified Maslow hierarchy.

Needs describe human outcomes, not equipment, technologies, industries or research topics.

The six existing technical domains remain as cross-cutting classifications. They must not compete with the human-needs hierarchy.

Do not create additional needs or domains without maintainer approval.

### 2.2 Capability maps

Retain all 25 existing capability maps.

A capability map describes the combination of functions required to achieve a defined outcome.

Each map shall establish, where applicable:

- Intended outcome.
- Required capabilities.
- Conditional and optional capabilities.
- Functional dependencies.
- Alternative routes.
- Minimum, baseline and improved outcomes.
- Performance and acceptance criteria.
- Safety constraints.
- Demand and operating conditions.
- External dependencies.
- Unresolved technical questions.

Acceptance shall distinguish between criteria being defined and criteria being demonstrated.

Unknown performance values must remain unknown until supported. Do not manufacture numerical thresholds merely to complete a record.

Distinguish satisfaction of the human need from establishment of local productive capacity.

Capability maps shall reuse canonical capabilities. Do not duplicate a capability because it appears on several maps.

### 2.3 Capabilities

A capability describes a meaningful function that can be performed.

It must be:

- Functionally distinct.
- Independent of any particular technology or manufacturer.
- Expressed in terms of an outcome.
- Capable of being demonstrated.
- Reusable across applicable capability maps.

A capability must not be created merely because a task, resource, product, administrative step or research subject has been identified.

Apply the following tests to every proposed capability:

1. What can a person or community actually do as a result?
2. Is there a meaningful outcome?
3. Can the outcome be demonstrated?
4. Could different technologies provide the same function?
5. Is the function already represented elsewhere?
6. Is this instead a technology, dependency, process, competency, requirement or access arrangement?

Activities such as obtaining equipment, establishing inventories, determining requirements, purchasing materials and conducting administrative reviews are generally supporting activities, not standalone technical capabilities.

Retain legitimate non-technical capabilities where they represent substantive human or organisational functions, such as exchanging goods, transferring practical skills or governing shared assets.

### 2.4 Technologies

A technology describes a generic, recognisable means of performing a function.

Examples include:

- Metalworking lathe.
- FDM 3D printer.
- Reciprocating handpump.
- Centrifugal pump.
- Vapour-compression refrigeration.
- Photovoltaic generation.
- Timber air drying.
- Ceramic filtration.
- Electric resistance welding.

Technologies shall not be named after a particular manufacturer, implementation or open-source project unless the subject is genuinely implementation-specific and cannot usefully be generalised.

Each technology shall have one primary functional capability.

Secondary and tertiary capability relationships are permitted where technically justified. These relationships must describe actual functional contributions, not incidental associations.

A technology shall exist once in the canonical catalogue, regardless of the number of capabilities, systems or industries that use it.

### 2.5 Engineering projects and designs

An engineering design is a specific implementation of a technology or a defined combination of technologies.

Examples:

- Prusa i3 or a particular RepRap design: implementation of FDM 3D printing.
- Gingery metal lathe: implementation of metalworking lathe technology.
- Afridev handpump: implementation of reciprocating pumping technology.
- AC timber workbench: a specific engineered implementation of a workbench.

Distinguish between:

- Third-party reference designs.
- Third-party designs compiled for technical evaluation.
- AC adaptations of existing designs.
- Original AC engineering designs.
- Experimental prototypes.
- Verified and physically validated revisions.

Do not present a collection of links as an engineering design.

Do not create an AC engineering project where a suitable existing design already resolves the problem, unless there is a defined reason to adapt or improve it.

## 3. Architecture ownership and change control

Implement the controlling architecture in the authoritative data model, validation routines, research prompts, engineering workflows and publishing logic.

Do not rely solely on natural-language agent instructions.

Research and engineering agents may:

- Improve existing records.
- Identify new technologies.
- Investigate additional implementations.
- Correct technical errors.
- Develop designs within approved functional boundaries.
- Propose architecture changes when necessary.

Agents may not autonomously restructure the needs hierarchy, capability maps or canonical capability definitions.

Structural changes require maintainer approval.

Do not create placeholder records to satisfy database requirements.

Use existing persistent identifiers where possible. Retired and merged identifiers must resolve to their successor or an appropriate historical record.

## 4. Capability and capability-map remediation

The architectural review has established that all 25 maps should be retained.

Complete the remaining semantic corrections before locking the architecture.

Review and consolidate:

- Acquisition and procurement activities masquerading as capabilities.
- Administrative and planning steps without a distinct functional outcome.
- Duplicated maintenance and inspection functions.
- Technology-specific capabilities.
- Capabilities named after individual implementations.
- Bundled functions that require materially different technologies.
- Genuine omissions in productive functions.

Apply the following specific corrections wherever the corresponding legacy records remain:

| Existing issue | Required treatment |
|---|---|
| Obtaining seed | Seed access is a supply requirement; seed propagation, production and preservation are productive functions |
| Obtaining garments and fabrics | Supply and access belong to dependency analysis; textile production, garment manufacture and repair are capabilities |
| Obtaining protective clothing | Access and selection belong to safety requirements; do not imply local manufacture of certified PPE |
| Determining clothing requirements | Supporting requirements analysis, not an independent productive capability |
| Photovoltaic generation as a separate capability | Technology under the appropriate electrical-generation capability |
| Prusa/RepRap as a generic manufacturing reference | FDM 3D printing technology, with specific implementations beneath it |
| Combined small-ruminant and beekeeping functions | Separate technically distinct husbandry functions |
| Domestic hot water bundled into unrelated building functions | Establish a distinct thermal-service function where justified |
| Equipment inventory, checkout and custody records | Consolidate under substantive shared-asset management functions |
| Technology selection and procurement steps | Supporting knowledge, engineering or access arrangements |
| Repeated workshop and asset repair functions | Reuse canonical repair and maintenance capabilities |

These are implementation directions, not permission to invent replacement capabilities indiscriminately.

Correct affected map dependencies and acceptance logic when records are merged, split or retired.

Ensure that:

- Every required node has a legitimate functional purpose.
- All references resolve.
- Conditional requirements are actually conditional.
- Alternative technologies are not incorrectly treated as cumulative requirements.
- Maintenance, consumables, energy and material dependencies are represented.
- A capability is not considered demonstrated merely because a technology or design is documented.

The candidate air, essential healthcare and household safety maps require targeted completion and appropriate independent review. Retain their safety boundaries. Do not approve them merely to achieve an approved-map count of 25.

## 5. Integrate the means of production

Consolidate the parallel means-of-production library into the canonical architecture.

Preserve its useful equipment, materials, processes, enterprise relationships, source references and dependency information.

Classify each existing object according to what it actually represents:

| Object | Canonical type |
|---|---|
| Drill press | Technology |
| Manual metal lathe | Technology |
| Particular open-source lathe design | Engineering design |
| Steel stock | Material |
| Rolling-element bearing | Component |
| Turning a shaft | Production process |
| Machining components | Capability |
| Workshop | Productive system |
| Agricultural machinery repair service | Productive service |
| Equipment hiring | Access arrangement |

The existing means-of-production navigation may be retained as a generated view of canonical records.

It must not remain an independently maintained technical database with separate capability identifiers, duplicated technology descriptions and unresolved relationships.

Where a legacy equipment entry contains no substantive technical information, consolidate it into the relevant technology record or preserve it as an explicitly unassessed research candidate.

Do not generate a full technical article for every imported equipment entry merely to complete migration.

## 6. Technology reference pages

Technology pages shall become useful technical references rather than wrappers around researched projects.

Where relevant, a developed technology page should explain:

- The function performed.
- Operating principles.
- Technology variants.
- Typical operating envelopes.
- Inputs and outputs.
- Components and materials.
- Energy requirements.
- Skills and equipment needed.
- Industrial dependencies.
- Performance and limitations.
- Common failure modes.
- Maintenance and repair.
- Comparative economics.
- Relevant standards.
- Existing engineering designs.
- Further technical literature.
- Outstanding engineering questions.

Use technical drawings, photographs, schematics, graphs and comparative tables where they materially improve understanding.

Prefer concise, substantive technical explanations over mandatory sections populated with boilerplate.

A minimally developed technology record shall be identified as such rather than padded with speculative content.

## 7. Separate technology maturity from design maturity

Technology maturity, evidence for a specific implementation and AC engineering release status are separate properties.

For example, photovoltaic pumping is an established technology. A particular open-source pump controller may nevertheless be experimental or unverified.

An established technology must not be downgraded because research agents have failed to locate evidence for a particular design.

Likewise, using established technologies does not establish that an AC design is reliable.

Maintain separate assessments for:

- Technology maturity.
- Design-specific supporting evidence.
- Independent design review.
- Physical validation.
- Independent replication.
- Safety and release status.

Retain the useful aspects of the existing B0–B7 and E0–E5 frameworks, but ensure that each classification has a clear subject and cannot be mistaken for an engineering approval.

## 8. Research methodology

Research shall be capability-driven and technology-oriented.

The normal sequence is:

1. Identify the functional requirement.
2. Retrieve existing AC knowledge.
3. Establish the relevant technical principles.
4. Identify established and competing technologies.
5. Locate useful reference designs and technical literature.
6. Assess performance, cost, dependencies and limitations.
7. Determine whether an engineering intervention is justified.
8. Improve the existing knowledge base.

Do not start research by looking exclusively for open-source projects.

Research conventional, historical, commercial and public-domain technologies as well as open-source implementations.

Established solutions should not be ignored simply because they lack a GitHub repository.

Prefer:

- Authoritative engineering textbooks.
- Technical handbooks.
- Agricultural and industrial extension publications.
- Established technical standards.
- Government technical publications.
- Manufacturer engineering data.
- Peer-reviewed research.
- Independent experiments and field evaluations.
- Well-documented historical designs.

Use project repositories and developer claims as appropriate, but do not treat them as independent performance validation.

Research should be allowed to conclude that:

- Existing knowledge is sufficient.
- A technology already resolves the problem.
- A proposed design is unsuitable.
- An engineering problem does not warrant further investigation.
- No useful new finding was established.

Do not require new content as a condition of successful research-job completion.

## 9. Release parked research

Remove the administrative parking restriction from the following projects and reclassify them according to their actual functions.

| Project | Research destination |
|---|---|
| Aponix Vertical Barrel | Intensive crop cultivation |
| Baby Buddy | Infant care and monitoring |
| EnergyPlus | Building thermal engineering |
| Faircap | Water filtration |
| Farm Hack mobile chicken coop | Poultry housing |
| Farm Hack pedal-powered root washer | Post-harvest cleaning |
| Glia Face Shield | Protective equipment |
| Mycodo | Environmental monitoring and control |
| Open Food Network | Cooperative purchasing and selling |
| OSE Power Cube | Machine power and hydraulics |
| OSE Universal Rotor | Rotating machinery and mechanical transmission |
| OSE Rocket Stove | Cooking or heating, according to actual design |
| PAROL6 desktop robot arm | Manufacturing automation |
| Potters for Peace | Ceramic drinking-water filtration |

Releasing these projects authorises research and reassessment only.

It does not approve their engineering, safety, licensing, performance or suitability for construction.

Prioritise technically useful physical technologies over software projects unless the software directly enables a productive system or resolves a defined technical problem.

## 10. Establish the technical library

Develop a searchable technical library serving both human readers and research agents.

The library shall include, where legally distributable or accessible:

- Engineering textbooks.
- Workshop manuals.
- Machine construction literature.
- Material property references.
- Agricultural publications.
- Technical handbooks.
- Historical practical engineering literature.
- Standards references.
- Technical reports.
- Public-domain engineering drawings.
- Relevant parts of existing open technical libraries.

Include the Gingery workshop construction series, Whole Earth Catalog references, suitable Appropedia and Open Source Ecology material, agricultural extension publications and other historical technical resources as appropriate.

Respect copyright. Where redistribution is not permitted, catalogue and link to the source instead.

Index useful chapters, tables, drawings, equations and technical methods.

Technology and engineering pages should link to the relevant part of a publication, not merely to its cover page.

Do not unnecessarily reproduce established technical knowledge in AI-generated prose when the original reference already communicates it effectively.

## 11. Reusable engineering knowledge

Develop a shared collection of reusable engineering methods, calculations, material data and design practices.

Initial priorities include:

- Beam strength and deflection.
- Structural stability.
- Fastener and joint assessment.
- Shaft and bearing calculations.
- Mechanical power transmission.
- Hydraulic and pneumatic calculations.
- Pump and pipe-system calculations.
- Heat transfer and insulation.
- Electrical load and voltage-drop calculations.
- Material quantities and cutting optimisation.
- Production throughput and material yields.

Each reusable method shall include:

- Authoritative technical basis.
- Defined inputs and units.
- Equations and implementation.
- Assumptions.
- Applicability limits.
- Known limitations.
- Worked examples.
- Numerical regression tests.
- Verification status.
- Revision history.

Use deterministic computational methods wherever practicable.

Do not allow LLM-generated calculations to substitute for tested calculation implementations.

Engineering agents should reuse verified methods rather than independently deriving the same calculations for each design.

Extend the calculation library in response to actual engineering work, rather than attempting to construct an exhaustive engineering software package in advance.

## 12. Engineering methodology

Adopt before adapting. Adapt before inventing. Produce before expanding.

Engineering work shall begin with a defined functional requirement.

Establish, as applicable:

- Intended application.
- Required performance.
- Capacity and working envelope.
- Operating environment.
- Duty cycle.
- Accuracy and tolerances.
- Available materials and components.
- Manufacturing constraints.
- Maintenance requirements.
- Safety requirements.
- Cost constraints.
- Acceptance criteria.

Compare existing technologies and designs before authorising original engineering.

An engineering project should proceed through requirements, concept selection, engineering analysis, detailed design, independent review, physical validation and revision as appropriate to its risk and complexity.

Derive acceptance tests from engineering requirements.

Do not design an arbitrary machine and subsequently invent requirements to justify it.

## 13. Engineering deliverables

An AC engineering pack shall contain sufficient information to understand and reproduce its particular revision, subject to its documented verification and release status.

Include, where applicable:

- Design requirements.
- Operating principles.
- General arrangement drawings.
- Dimensioned manufacturing drawings.
- Assembly and exploded views.
- Editable CAD.
- Electrical and control schematics.
- Quantified bill of materials.
- Material specifications.
- Cutting and machining lists.
- Required tooling and competencies.
- Engineering calculations.
- Construction and assembly instructions.
- Estimated costs and pricing basis.
- Commissioning and acceptance tests.
- Operating instructions.
- Maintenance instructions.
- Hazards and operating limitations.
- Validation records.
- Revision history and licensing.

All published drawings, BOMs, calculations and instructions must refer to the same design revision.

Publish independently downloadable engineering packs suitable for offline workshop use.

A third-party design compilation shall remain clearly distinguished from an AC-owned engineering pack.

## 14. Parametric engineering

Where useful, develop configurable engineering designs from common parameterised models.

Avoid separate, substantially duplicated designs for different dimensions or locally available materials.

Parameter changes shall regenerate the applicable:

- Geometry.
- Drawings.
- Material quantities.
- BOM.
- Calculations.
- Acceptance criteria.

Define permissible parameter ranges and engineering constraints.

A parameterised design must not imply that every possible configuration has been validated.

Changed configurations require appropriate engineering checks and validation proportional to the changes.

Build on existing engineering-generation tools rather than unnecessarily replacing them.

## 15. Industrial dependencies and productive independence

Retain the B0–B7 industrial dependency framework but supplement it with actual dependency analysis.

Identify:

- Required raw materials.
- Manufactured components.
- Specialised equipment.
- Energy and utilities.
- Consumables.
- Replacement parts.
- Skills.
- External services.
- Regulatory dependencies.
- Supply-chain vulnerabilities.

Where appropriate, distinguish dependencies that can be:

- Produced locally.
- Recovered or reclaimed.
- Repaired locally.
- Substituted.
- Obtained regionally.
- Purchased externally.
- Reduced through engineering improvements.

Do not assume that a community must manufacture every component of its productive systems.

A technology may be highly valuable even if some components remain industrially dependent.

Evaluate ownership, shared access, regional services and external purchases separately from demonstrated local production capacity.

## 16. Productive systems and resource relationships

Retain productive systems as compositions of canonical capabilities, technologies, materials, components and processes.

A productive system should describe how practical resources interact to deliver useful services.

Represent:

- Inputs.
- Processes.
- Outputs.
- By-products.
- Waste streams.
- Equipment dependencies.
- Energy flows.
- Material recovery.
- Maintenance requirements.
- Labour and competencies.
- Productive services.
- Potential revenue or avoided expenditure.

Where useful, identify connections between systems.

For example:

- Timber processing supplies workshop materials.
- Suitable timber residues provide feedstock for other processes.
- Workshops maintain agricultural equipment.
- Agricultural systems supply food and appropriate organic residues.
- Resource recovery systems provide usable materials for further production.

Quantities, yields and economic relationships must be supported by evidence or transparent calculations.

Do not imply that conceptual material loops are technically safe, economically viable or closed without verification.

Avoid double-counting economic benefits between connected systems.

## 17. Modularity and interface standards

Retain modularity as a design principle.

However, interfaces shall be driven by actual engineering needs.

Prefer established industrial, mechanical, electrical and data standards where they are suitable.

Create an AC-specific interface specification only where:

- A genuine interoperability requirement exists.
- Existing standards do not sufficiently resolve the requirement.
- Applicable technologies and designs have been identified.
- The specification can be verified.
- There is a practical benefit to standardisation.

Do not generate hypothetical modules solely because two researched designs might share an interface.

Review the existing draft module catalogue.

Consolidate duplicates, correct misclassifications and retire unsupported abstractions while preserving useful engineering information.

Do not present compliance with an AC interface specification as evidence of regulatory compliance or functional safety.

## 18. Safety and engineering release

Apply engineering assurance proportionate to the consequences of failure.

Distinguish technical documentation, research findings, draft designs, reviewed designs and validated engineering releases.

Do not claim:

- Certification that has not been obtained.
- Compliance that has not been demonstrated.
- Safety performance inferred solely from component specifications.
- Suitability for medical, protective or safety-critical use without appropriate validation.
- Physical testing that has not occurred.

AI reviews and numerical simulations are not substitutes for physical validation.

Safety-critical engineering requires appropriately qualified independent assessment and any applicable regulatory or conformity requirements.

Where independent review or physical validation cannot be undertaken, clearly identify the outstanding limitation.

Research into an established safety technology may remain valuable even where AC cannot responsibly release a particular implementation for construction or use.

Do not weaken existing safety gates to improve publication or completion statistics.

## 19. Agent orchestration and research quality

Agents shall start work from current canonical knowledge, not from isolated prompts.

Each research or engineering job must have:

- A defined technical question or deliverable.
- A canonical subject.
- Relevant existing knowledge.
- A completion condition.
- An appropriate evidence requirement.
- A bounded scope.

Prevent repeated research into questions already adequately answered unless new evidence, changed requirements or identified errors justify reassessment.

Before retrying a failed review, determine whether the underlying defect has changed.

Prevent circular validation in which AI-generated content is used as evidence for subsequent AI-generated claims.

Where possible, use deterministic validation for schema integrity, units, calculations, reference integrity, file consistency and revision relationships.

Large-document ingestion shall use retrieval and targeted extraction rather than repeatedly loading entire publications into active model context.

Avoid indefinite research and verification loops.

Compute time is subordinate to technical quality, but repeated computation without measurable technical progress is waste.

## 20. Website and navigation

The public website shall expose a coherent technical knowledge base rather than the internal structure of the database or agent pipeline.

Primary navigation should make the following readily discoverable:

- Needs.
- Capability maps.
- Capabilities.
- Technologies.
- Productive systems.
- Engineering designs.
- Technical library.

Research findings, standards, dependencies and validation evidence should be accessible from the relevant technical subject.

Do not require readers to navigate through internal project identifiers or agent records to locate useful technical knowledge.

Technology pages shall link directly to their relevant designs.

Engineering pages shall provide meaningful drawings, specifications, BOMs, calculations and downloads.

Retain useful search functionality and offline access.

Avoid broken historical URLs by maintaining redirects or explicit supersession records.

Use plain technical language. Remove repeated AI-generated caveats, generic filler, inflated claims and unnecessary administrative terminology.

Material safety warnings and evidence limitations must remain prominent.

## 21. Licensing

Preserve the currently authorised project licensing policy pending any explicit maintainer decision to change it.

Clearly distinguish licensing for:

- AC software.
- AC hardware designs.
- AC technical documentation.
- Third-party reference designs.
- Third-party software.
- External technical literature.
- Data and images.

Identify what may be used, modified, manufactured and redistributed.

Do not assume a design is openly licensed merely because its documentation is publicly accessible.

Do not apply AC's licence to third-party material without authority.

Prioritise designs whose licensing is compatible with legitimate productive use and lawful distribution.

## 22. Development priorities

### Stage 1 — Architectural stabilisation

Complete the canonical capability, technology and engineering-design separation.

Resolve outstanding capability ownership and map-composition issues.

Integrate means-of-production records.

Implement architecture validation and migration checks.

Establish the architecture lock.

### Stage 2 — Recover and improve existing knowledge

Release parked research for appropriately scoped reassessment.

Consolidate duplicated research and project records.

Correct technology maturity classifications.

Begin the technical library.

Improve useful existing technology pages.

Review and consolidate the draft module catalogue.

### Stage 3 — Strengthen engineering foundations

Establish reusable engineering calculations.

Develop the design requirements and engineering-pack contracts.

Improve existing parametric engineering tools.

Correct inconsistencies in existing engineering packs.

Establish design review and validation requirements.

### Stage 4 — Complete useful productive designs

Prioritise existing workshop, timber-processing, cultivation and poultry engineering.

Resolve known engineering defects before initiating additional designs.

Progress existing workbench, sawhorse, storage, timber-drying, propagation and poultry-housing packs.

Prioritise the practical construction and validation of designs over further catalogue expansion.

Support the subsequent development of additional productive equipment, including aquaponics infrastructure, according to demonstrated requirements and dependencies.

### Stage 5 — Progressive productive-system integration

Demonstrate useful combinations of technologies and productive capabilities.

Establish material, energy, maintenance and economic relationships.

Expand the catalogue where new knowledge demonstrably improves productive capacity.

Prioritise independent reproduction and practical feedback.

Stages may overlap where technically independent. Do not create unnecessary global approval gates that prevent legitimate research or engineering work.

## 23. Acceptance criteria for redevelopment

Redevelopment is not complete merely because the website has been regenerated.

Demonstrate that:

1. The 18 needs, 25 maps and six technical domains are retained.
2. Capability definitions are functionally distinct.
3. Every active technology has a defined primary capability.
4. Secondary capability relationships are justified.
5. Engineering designs resolve to appropriate technologies.
6. Parallel technical catalogues are consolidated or generated from canonical records.
7. Capability-map references and acceptance logic remain valid.
8. Technology maturity and design evidence are separate.
9. Research cannot autonomously alter the locked architecture.
10. Duplicate research does not cause unbounded record growth.
11. Useful existing evidence and engineering files are preserved.
12. Engineering deliverables refer to consistent revisions.
13. Safety-critical release controls remain effective.
14. Superseded URLs and identifiers are appropriately handled.
15. Parked research is available for legitimate reassessment.
16. Unresolved issues are explicitly recorded rather than concealed.

Run positive and negative validation tests.

Include test cases that deliberately attempt to introduce:

- Duplicate capabilities.
- Brand-specific capabilities.
- Acquisition activities as productive capabilities.
- Technologies without functional ownership.
- Designs without technology relationships.
- Invalid map dependencies.
- Circular mandatory dependencies.
- Unsupported verification claims.
- Inconsistent engineering revisions.
- Unauthorised architecture changes.

The system must reject or appropriately quarantine invalid changes.

## 24. Implementation and reporting

Implement these changes through bounded, reviewable migrations and development increments.

Reuse existing infrastructure wherever suitable.

Do not rewrite functioning systems without a defined technical reason.

Provide:

- A migration inventory.
- The disposition of merged, retired and reclassified records.
- Architecture validation results.
- Engineering and research workflow changes.
- Outstanding technical issues.
- Evidence of successful publication.

Report substantive decisions and unresolved issues, not lengthy descriptions of routine development activity.

Do not make the maintainer repeatedly approve routine research findings, ordinary technology additions or minor editorial corrections.

Escalate decisions that materially affect architecture, engineering safety, licensing or project direction.

## 25. Overarching instruction

Applied Commons must progressively become more useful, more technically reliable and easier to reproduce.

Every research cycle should improve the quality of accumulated knowledge.

Every engineering cycle should benefit from previously established engineering methods.

Every new technology should have a legitimate functional purpose.

Every design should address an actual requirement.

The objective is not to document everything humanity knows.

The objective is to make humanity's useful productive knowledge increasingly accessible, practical and reproducible.
