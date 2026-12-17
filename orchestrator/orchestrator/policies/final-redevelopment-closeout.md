# Applied Commons — Final Redevelopment Closeout

The Phase 8 database architecture changes have been independently reviewed at source commit c5e3803.

The explicit entity types, technology specialisation, composition relationships, research subject fields, design revision registration and maintainer authentication represent substantial progress. Preserve these changes.

Do not undertake another general architectural redesign.

The following completion items remain.

## 1. Knowledge inheritance

Implement retrieval of applicable technical knowledge from parent technologies and relevant component technologies.

Update research and engineering job context to use canonical technical subjects and these relationships, rather than relying predominantly on projects sharing a capability.

Preserve source provenance and applicability conditions. Do not inherit design approval, safety certification, physical validation or unsupported quantitative performance claims.

## 2. Research workflow

Complete the transition from need-driven and project-dependent research to technical-subject-driven research.

Projects may remain administrative containers, but must not determine technical knowledge ownership.

Remove operational reliance on legacy need classifications where canonical graph relationships can provide the information.

Allow legitimate capability and technology research without requiring an unrelated engineering project.

Update public research navigation accordingly.

## 3. Technology catalogue

Complete the previously identified technology ownership, granularity and resource-classification corrections.

Provide independently navigable technology reference pages showing parent technologies, component relationships, applicable knowledge, engineering designs and references.

Demonstrate these using pumps, lathes, electric motors and aquaponics.

## 4. Production library

Continue reconciling imported equipment and production records against canonical technical entities.

Report confirmed, candidate, unresolved and rejected mappings.

Preserve source records without maintaining a competing technical taxonomy.

## 5. Engineering

Retain the shared calculation library and versioned engineering packs.

Continue independent reviews of the current revisions.

Use the timber conversion productive system as the model for subsequent productive systems, particularly aquaponics.

## 6. Acceptance

Run the Phase 8 acceptance script against the live database.

Provide its complete output, together with the latest automated test results, database migration reconciliation counts and unresolved research-subject counts.

Demonstrate inherited knowledge retrieval, not merely the existence of parent relationships.

Distinguish completed software infrastructure, completed data migration and outstanding technical research.

Do not generate additional architecture reports or administrative structures where executable tests and concise migration results provide sufficient evidence.

## Maintainer decisions, 2026-12-17

- Technical reference resources (publications, calculators, design tools, modelling libraries) are records of kind `reference`: about one technology, never an engineering design (migration 036).
- Lathes are split by machine type: a generic lathe technology with manual and CNC specialisations; the lathe designs move to them, and manual and CNC machining are rejected as superseded, keeping their evidence. Mills and drills follow the same rule later.
- A candidate capability for growing crops without soil, on the food map, holds aquaponics and hydroponics, keeping a route from protected cultivation. A fish capability is the maintainer's decision.
