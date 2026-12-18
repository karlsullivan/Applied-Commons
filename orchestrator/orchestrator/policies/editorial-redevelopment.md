# Applied Commons — Editorial, Presentation and Usability Redevelopment

**Reference publication:** 78bd98a, 18 December 2026.

## 1. Objective

Applied Commons has established a substantially improved architecture, rationalised its capability catalogue and simplified its primary navigation. These improvements shall be retained.

However, the public website continues to resemble a database export rather than a deliberately designed technical publication.

The objective of this redevelopment is to make Applied Commons a coherent, accessible and technically useful combination of:

- An illustrated technical encyclopaedia.
- An engineering reference handbook.
- A library of established technical knowledge.
- A collection of reproducible engineering designs.
- A practical guide to establishing local productive capacity.

The public website shall communicate technical knowledge, not the administrative process through which that knowledge was obtained.

Do not undertake another general architecture redesign.

## 2. Controlling architecture

Retain the established architecture:

- Human needs determine the capabilities required.
- Capability maps describe how capabilities interact to satisfy a need.
- Capabilities describe meaningful, technology-independent functions.
- Technologies provide those capabilities.
- Engineering designs realise technologies.
- Research establishes and improves technical knowledge and engineering designs.
- Physical validation establishes actual performance.
- Technical literature and calculation methods support the above.
- Productive systems combine capabilities, technologies and engineering into functioning systems.

Technical domains remain classifications, not an additional architectural layer.

Do not create new entity types, approval mechanisms, administrative workflows or parallel catalogues merely to improve presentation.

## 3. Primary navigation

Retain the simplified primary navigation:

**Needs | Capabilities | Technologies | Engineering | Library | Search**

Productive systems shall remain prominently discoverable from the homepage and relevant technical pages.

Capability maps belong within individual need pages.

Research administration, draft modules, historical records and imported production-library material shall be secondary resources rather than competing primary destinations.

Preserve stable URLs and provide redirects where necessary.

## 4. Homepage

Retain the existing visual identity, project purpose and modified Maslow hierarchy.

Improve the homepage's emphasis on useful technical outputs.

Prominently present:

- Human needs and their capability maps.
- Developed productive systems.
- Available engineering designs.
- Access to the technology knowledge base.
- Access to the technical library.

Distinguish developed productive systems from preliminary equipment collections and conceptual systems.

Do not present equipment counts, research counts, candidate counts or other administrative statistics as evidence of productive capability.

Show actual engineering renders and illustrations wherever suitable.

Avoid adding further homepage sections without a clear user benefit.

## 5. Human needs pages

Each individual need page shall contain:

1. A concise explanation of the need.
2. The required outcomes.
3. Relevant capability maps.
4. Minimum, baseline and improved service requirements.
5. Related productive systems.
6. Relevant supporting needs where appropriate.

Remove direct research-project catalogues from the main need-page presentation.

Research shall be discoverable through the relevant capabilities, technologies and engineering designs.

For example, window insulation research belongs with thermal-envelope technologies, not directly within a catalogue of projects addressing sleep.

Where a need has limited development, present that honestly and concisely. Do not populate it with tangential research simply to make the page appear complete.

## 6. Capability map presentation

Capability maps shall remain embedded within need pages.

The current diagrams expose too many relationships and internal classifications simultaneously.

Provide a concise, outcome-focused default presentation showing:

- The required outcome.
- Principal capabilities.
- Alternative functional pathways.
- Important dependencies.
- Conditional requirements where they materially affect the outcome.

Retain the complete engineering dependency graph as an expandable or full-screen view.

Generate both presentations from the same canonical data. Do not maintain independent maps that can diverge.

Remove internal node identifiers and administrative terminology from the default view.

Ensure that capability nodes link directly to their canonical capability pages.

Improve diagram layout to minimise crossing lines, unnecessary visual complexity and excessive whitespace.

Provide a usable mobile presentation without requiring the reader to navigate an unnecessarily wide diagram.

Where the map contains multiple possible technology-independent pathways, communicate the alternatives accurately. Do not simplify a conditional relationship into an unconditional requirement.

Replace phrases such as "acceptance criteria defined" with meaningful descriptions of the required outcomes.

Detailed acceptance criteria, verification methods and supporting evidence shall remain available.

## 7. Capability catalogue

Retain the compact alphabetical directory introduced in the latest publication.

Provide:

- Search.
- Alphabetical navigation.
- Technical domain filtering.
- Human need filtering.

Do not reintroduce large technical-domain cards, lengthy descriptions, research statistics or administrative status indicators.

Technical domains shall be selectable filters.

The directory should function as an index, not as a collection of miniature technical articles.

## 8. Individual capability pages

A capability page shall primarily answer:

**What must be achieved, and what technologies can achieve it?**

Use the following information hierarchy:

### Function

A concise explanation of the capability and its required output.

### Available technologies

A compact list or comparison of technologies that provide the capability.

Where supported by evidence, compare:

- Typical applications.
- Operating capacity.
- Resource requirements.
- Industrial dependencies.
- Maintenance requirements.
- Relative advantages and limitations.

Do not invent comparative performance figures or rankings.

### Dependencies and relationships

Identify the other capabilities required or supported.

### Needs served

Link to the relevant human needs and capability maps.

### Supporting information

Provide access to evidence, technical requirements, research records and historical information.

Remove duplicated technology lists and descriptions.

Do not reproduce detailed engineering content that belongs on technology or design pages.

Keep material safety requirements and limitations prominent.

## 9. Technology catalogue

Retain the compact technology directory.

Provide:

- Alphabetical browsing.
- Search and recognised technical aliases.
- Technical subject filters.
- Expandable technology families.
- Direct access to parent and specialised technologies.

Do not repeat the catalogue in several different lengthy arrangements.

Ensure that the search and filters are understandable without knowledge of AC's internal classification system.

## 10. Technology articles

Technology articles are the principal editorial priority.

The current articles frequently consist of definitions, individual research statements, administrative fields and lists of associated records.

Replace this approach with coherent, technically useful reference articles.

Where applicable, a developed technology article should address:

1. **Introduction:** What the technology is and what it achieves.
2. **Operating principles:** The physical, chemical, biological or computational principles involved.
3. **Construction and components:** Principal parts, materials and their functions.
4. **Variants:** Meaningful alternative configurations and specialisations.
5. **Applications:** Where the technology is suitable and unsuitable.
6. **Selection and sizing:** Engineering considerations, equations and worked examples.
7. **Performance:** Supported operating ranges, efficiencies, capacities and limitations.
8. **Manufacturing and dependencies:** Equipment, materials, skills and processes required.
9. **Operation and maintenance:** Practical requirements throughout the technology's lifecycle.
10. **Failure modes and safety:** Credible hazards, limitations and appropriate controls.
11. **Engineering designs:** Available AC engineering packs and external reference implementations.
12. **Technical references:** Established literature, standards and source material.

This is a flexible editorial structure, not a mandatory collection of empty headings.

A technology with limited research should have a concise, honest article rather than artificial content added to satisfy a template.

Do not repeat the introductory definition under multiple headings.

## 11. Editorial synthesis and research publication

Raw research findings shall not be rendered indiscriminately as public technical knowledge.

Introduce an editorial synthesis step within the existing research and publication workflow.

The synthesis shall:

- Combine compatible findings into coherent technical explanations.
- Remove duplication.
- Resolve differences where evidence permits.
- Clearly explain unresolved technical disagreements.
- Preserve citations and source provenance.
- Distinguish measured results, calculated values, estimates and assumptions.
- Retain material limitations and uncertainty.
- Avoid unsupported generalisations.

The published article must not contain internal database-review commentary such as:

- "Record lists failure_modes: []".
- "The record's description states".
- "The external_dependencies field contains".
- "The implementation record is missing".
- Administrative reconciliation instructions.
- Migration notes.
- Agent review commentary.
- Internal assessment identifiers presented as technical facts.

These statements may remain in the underlying research or verification records, but they are not suitable article content.

Do not simply remove uncertainty associated with such findings. Translate genuine technical uncertainty into meaningful technical language.

Do not create a separate editorial approval bureaucracy. Use existing evidence, revision and review mechanisms.

## 12. Technology specialisation and inheritance

Retain the established technology specialisation and component relationships.

Present shared technical knowledge once, at the appropriate parent or component technology.

Specialised technology articles shall concentrate on their distinguishing characteristics, applications, engineering requirements and limitations.

For example:

- Centrifugal pumps explain common hydraulic principles.
- Shaft-sealed centrifugal pumps explain shaft transmission, seals and packing.
- Magnetic-drive centrifugal pumps explain magnetic coupling, containment shells and associated limitations.
- Electric motor articles explain motor principles and selection independently of the equipment using them.

Inherited knowledge must be relevant to the specific technology and application.

Do not reproduce unrelated statistics, research findings, design-specific performance or approval states merely because a graph relationship exists.

Use concise contextual summaries and links where they are sufficient.

Retain the provenance of inherited technical knowledge.

## 13. Technical illustrations

Substantially improve technical visual communication.

Prioritise:

- Labelled component diagrams.
- Sectional and cutaway drawings.
- Operating-principle illustrations.
- Process flow diagrams.
- Material and energy flow diagrams.
- Electrical and control schematics.
- Characteristic curves and engineering charts.
- Dimensioned engineering drawings.
- CAD renders.
- Construction and assembly illustrations.

Use established technical literature, appropriately licensed diagrams, original CAD renders and deterministic drawing methods wherever practical.

Do not use decorative imagery as a substitute for technical explanation.

Generated technical illustrations shall be checked against the described operating principle, geometry and component relationships.

Do not present generated images as evidence of physical construction or validation.

Preserve licensing and source attribution.

Prioritise technical illustration development for technologies where visual explanation materially improves understanding.

## 14. Engineering methods

Retain the shared, versioned calculation library.

Integrate applicable engineering methods into technology and productive-system articles.

A reader should be able to progress naturally from understanding a technology to calculating the required capacity and selecting or developing a suitable design.

Present engineering methods using:

- Meaningful technical titles.
- Readable mathematical equations.
- Defined variables and units.
- Worked examples.
- Applicable standards and source references.
- Assumptions and operating limits.
- Links to technologies and designs that use the method.

Software function names are supporting implementation information, not the primary public-facing description.

Do not list every calculation associated with an engineering pack when only a subset is relevant to the technology being described.

Where appropriate, provide interactive calculators using the existing deterministic methods.

Do not create separate implementations of equations that already exist in the shared calculation library.

## 15. Engineering designs

Retain the existing engineering packs, drawings, CAD models, calculations and construction documentation.

These represent some of the strongest work within Applied Commons.

Engineering pages shall lead with:

- The design and its purpose.
- An actual CAD render or engineering illustration.
- Principal specifications.
- Dimensions and operating limits.
- Estimated material costs and pricing completeness.
- Clear validation and release status.

Organise detailed information into:

### Design

Requirements, drawings, models, specifications and engineering calculations.

### Construction

Bill of materials, tooling requirements, cutting lists, assembly instructions and construction illustrations.

### Verification

Hazards, safety controls, inspection requirements, commissioning tests and physical validation results.

### Downloads

Complete downloadable engineering packages, including editable source files.

Provide a single downloadable archive for each published engineering revision.

The archive shall be generated from the authoritative revision and include its manifest, drawings, models, BOM, calculations, construction documentation, commissioning requirements and applicable licence information.

Verify archive completeness and reproducibility.

Clearly distinguish:

- Draft designs.
- Designs released for controlled prototype construction.
- Physically tested designs.
- Independently replicated designs.

Do not represent digital calculation success or AI-assisted review as physical validation or professional engineering certification.

## 16. Productive systems

Productive systems should become a major practical entry point into Applied Commons.

Retain the timber conversion and aquaponics systems and improve their presentation.

Each system shall begin with:

- Its purpose.
- A meaningful process diagram.
- Principal inputs and outputs.
- Reference capacity.
- Major equipment and technologies.
- External dependencies.
- Development and validation status.

The detailed system description should address:

- Material flows.
- Energy flows.
- Resource consumption.
- Process capacities.
- Operating conditions.
- Control and automation.
- Reliability and failure response.
- Labour requirements.
- Capital and operating costs.
- Maintenance requirements.
- Waste and coproduct utilisation.
- Relevant engineering designs.
- Outstanding engineering questions.

Distinguish reference-system figures from measured AC performance.

Make process-diagram elements link to the relevant technologies, capabilities, calculation methods and engineering designs.

Correct misleading database-derived presentation, such as describing aquaponics as producing zero products when its intended outputs are fish and vegetables.

Clearly distinguish developed productive systems from conceptual equipment collections.

The system pages should help a reader understand, assess and eventually implement the system.

## 17. Technical library

Redevelop the library as a searchable technical reference collection.

Provide independently discoverable records for:

- Books and engineering handbooks.
- Technical manuals.
- Historical publications.
- Research papers.
- Standards.
- Engineering methods.
- Relevant open technical resources.

Support searching by title, author, subject, publication type and year.

Each publication record should contain, where available:

- Title.
- Author or publishing organisation.
- Publication year.
- Edition or revision.
- Technical subject.
- Concise description of its usefulness.
- Source location.
- Licence and access conditions.
- Relevant chapters, tables or clauses.
- Technologies, engineering methods and designs that reference it.

A publication shall have one canonical identity, regardless of how many technologies or designs use it.

Avoid repeatedly presenting the same publication in independent library sections.

Distinguish a technical publication from an engineering design or software implementation.

For example, the Gingery books belong primarily within the technical literature, with their individual designs referenced by the relevant technologies.

Continue developing the historical technical library. Research agents shall consult relevant existing literature before undertaking redundant research or engineering.

Do not reproduce copyrighted material without appropriate permission.

## 18. Legacy means-of-production library

The imported production library contains useful information but continues to operate as a competing knowledge base.

It includes equipment records, process routes, potential enterprises, conceptual service systems and candidate designs.

Retain its source material and provenance.

Remove its prominence as an independent public-facing technical catalogue.

Integrate its useful information incrementally into canonical records when relevant to actual technical work.

For example:

- Equipment requirements belong with technologies and productive systems.
- Material requirements belong with engineering designs and processes.
- Manufacturing routes belong with the relevant technologies.
- Enterprise economics belong with the productive systems or activities being evaluated.
- External designs belong with their appropriate technologies.
- Technical publications belong in the library.

Do not automatically convert every imported record into a new technology, capability or engineering design.

Do not undertake another comprehensive migration programme solely to eliminate historical records.

Retain unresolved material as a clearly identified source archive until it becomes relevant.

## 19. Draft modules

Stop promoting speculative modules as a separate class of developed engineering deliverable.

Retain existing module records as preliminary engineering research where they contain useful information.

Future reusable modules should emerge from actual engineering requirements and designs.

A module should represent a meaningful reusable assembly, subsystem or implementation with defined interfaces and applicable engineering documentation.

Do not generate modules simply because a research project has been discovered.

Do not present speculative BOMs, cost estimates and interface definitions as evidence of completed engineering.

Integrate legitimate modules into the technologies and engineering designs that use them.

## 20. Research catalogue

Retain research records for transparency, provenance and ongoing technical work.

However, the research catalogue is a supporting resource, not the principal knowledge base.

Clearly distinguish:

- Technical literature.
- External reference designs.
- Software and data resources.
- Preliminary research.
- Assessed technologies.
- AC engineering designs.
- Deferred research.

Do not organise technical research primarily by human need.

Do not promote research stages, project counts or agent activity as evidence that a productive capability exists.

Provide concise summaries and direct access to the technical subject being investigated.

Retain the existing pagination and filtering improvements.

## 21. Search and discoverability

Improve the unified search facility using the existing static-site infrastructure.

Relevance shall take precedence over internal record classification.

Prioritise:

1. Exact technical subject and title matches.
2. Recognised technical aliases.
3. Strong title matches.
4. Relevant canonical technology, capability and engineering records.
5. Supporting literature and engineering methods.
6. Related research and source material.

Clearly distinguish search result types.

An AC engineering pack, an external reference design, a book, a software implementation and a preliminary research record shall not appear as equivalent deliverables.

Remove duplicate technical-domain entries from the search index.

Do not promote archived equipment records, speculative modules and preliminary research above relevant canonical technical articles.

Allow archived material to be searched explicitly.

Test representative queries including:

- Pump.
- Centrifugal pump.
- Magnetic-drive pump.
- Lathe.
- Workbench.
- Aquaponics.
- PLC.
- Air compressor.
- Biofilter.
- Gingery.
- Solar photovoltaic.

Missing canonical technical subjects should be identified as research gaps rather than concealed through search ranking.

## 22. Visual and editorial consistency

Use a consistent visual language across the website.

Prioritise:

- Clear typography.
- Readable article widths.
- Meaningful headings.
- Consistent spacing.
- Appropriate information density.
- Technical illustrations placed beside the information they explain.
- Tables for genuine comparisons.
- Diagrams for functional and physical relationships.
- Consistent navigation between related subjects.

Avoid:

- Excessive cards.
- Excessive badges.
- Decorative icons without meaning.
- Repeated page titles and descriptions.
- Large collections of administrative metadata.
- Artificially inflated headings and sections.
- Generic AI-generated introductory and concluding paragraphs.
- Repetitive descriptions of the AC research process.
- Empty template sections.
- Unnecessary statements about what a database record contains.

Technical articles should be written in direct, professional engineering language.

Use progressive disclosure where supporting information would otherwise overwhelm the principal subject.

Do not hide safety-critical information or uncertainty simply to achieve a cleaner appearance.

## 23. Website quality and accessibility

Preserve the existing static-site approach, offline availability, responsive styling, canonical URLs and light/dark themes.

Perform a complete automated site audit covering:

- Internal links.
- Cross-page fragment links.
- Image and asset references.
- Duplicate HTML identifiers.
- Search-index targets.
- Redirects.
- Canonical URLs.
- Sitemap contents.
- Superseded records.
- Downloadable archive completeness.
- HTML validity.

Review rendered pages on desktop and mobile devices.

Check:

- Text readability.
- Keyboard navigation.
- Focus indicators.
- Colour contrast.
- Accessible labels.
- Appropriate alternative text for meaningful images.
- Diagram readability.
- Horizontal scrolling.
- Table usability.
- Navigation consistency.

Avoid indexing administrative archives and superseded pages as competing primary technical articles.

Preserve access to historical records through appropriate links.

## 24. Reference pages before general deployment

Do not immediately regenerate the entire website using another untested generic template.

First establish exemplary pages demonstrating the required editorial and presentation quality.

### Water need

Clear outcome-focused capability maps and service-level requirements.

### Water lifting capability

Concise, useful comparison of available water-lifting technologies.

### Centrifugal pumps

A coherent illustrated engineering reference article, including hydraulic principles, selection, performance, components and maintenance.

### Magnetic-drive centrifugal pumps

Specialised technical knowledge without unnecessary duplication of the parent article.

### Manual metalworking lathe

Operating principles, labelled machine components, typical operations, selection, manufacturing dependencies and established technical literature.

### Aquaponics

An integrated productive-system presentation, with process diagram, sizing methods, energy requirements, instrumentation and engineering dependencies.

### Timber workbench

A complete engineering design page with actual drawings, construction information, verification requirements and downloadable revision archive.

### Technical library

A concise, searchable reference directory with independently discoverable publications and calculation methods.

### Capability and technology directories

Compact and functional indexes without administrative clutter.

Review the rendered examples before applying the presentation approach across the remaining site.

## 25. Acceptance criteria

The redevelopment shall be considered successful when:

- A visitor can understand a human need and its capability maps without encountering unrelated research catalogues.
- A visitor can identify and compare the technologies that provide a capability.
- Technology articles communicate coherent technical knowledge rather than raw database findings.
- Technology specialisations contain relevant distinguishing information.
- Important physical technologies have useful, technically accurate illustrations.
- Engineering methods are discoverable from the technologies and systems that use them.
- Engineering designs can be downloaded as complete, reproducible revisions.
- Productive systems clearly communicate their processes, dependencies, inputs and outputs.
- Technical publications are independently discoverable without duplication.
- Search prioritises relevant technical content.
- Legacy records remain preserved without dominating the public experience.
- Material safety and validation information remains clear.
- No additional architectural complexity has been introduced.

## 26. Implementation priorities

Execute in the following order:

1. Remove administrative and raw database commentary from primary public content.
2. Establish the exemplary technology articles.
3. Improve the need-page and capability-map presentation.
4. Refine individual capability pages.
5. Improve productive-system presentation and technical illustrations.
6. Reorganise the technical library.
7. Improve search relevance and result classification.
8. Demote legacy production and speculative module catalogues.
9. Complete individual engineering-pack downloads.
10. Perform site-wide technical and rendered usability checks.
11. Apply the accepted presentation templates across the remaining catalogue.

Continue legitimate technical research and engineering development in parallel.

Prioritise established technical literature, workshop engineering, timber processing and aquaponics.

Do not interrupt useful engineering work to pursue cosmetic perfection.

## 27. Constraints and reporting

Do not measure success through:

- Additional pages.
- Additional database records.
- Additional classifications.
- Additional research findings.
- Additional review stages.
- Additional administrative documentation.

Measure success through:

- Clarity.
- Technical usefulness.
- Ease of discovery.
- Accuracy.
- Reproducibility.
- Reduction of unnecessary visible complexity.
- Preservation and effective reuse of technical knowledge.

Provide a concise completion report identifying the implemented changes, representative pages, automated test results and remaining substantive limitations.

Do not generate extensive additional architecture reports.

The governing principle is:

**Applied Commons shall publish the useful technical knowledge resulting from its research, not expose the machinery of the research process as its principal product.**
