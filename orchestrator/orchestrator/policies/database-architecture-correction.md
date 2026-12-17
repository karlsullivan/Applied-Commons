# Applied Commons — Database Architecture Correction

The source database schema and API implementation have been reviewed at commit 587310ecfee89a179f859cf0429bc813e88ffa36.

The fundamental Applied Commons architecture remains unchanged.

The review identified that the legacy need-driven project catalogue and the newer capability graph continue to coexist as partially independent architectures.

The technology implementation model also explicitly permits only one level between a generic technology and its engineering implementation. This prevents the required technology specialisation architecture.

## Required changes

### 1. Explicit technical entity types

Establish an explicit semantic distinction between:

- Generic technologies.
- Specialised technologies.
- Engineering designs.
- Design revisions.
- Technical reference resources.
- Research subjects and findings.

Do not infer that a record is a technology merely because it has no technology parent.

Existing tables may be extended where appropriate.

### 2. Technology inheritance and composition

Implement technology specialisation independently of engineering design ownership.

Support arbitrary valid hierarchy depth, with cycle prevention.

Support typed technology-to-technology relationships, including composition, enabling technologies, alternatives, manufacturing and maintenance dependencies.

Demonstrate the implementation using conventional and magnetic-drive centrifugal pumps.

### 3. Functional ownership

Every technology shall have one effective primary capability, with additional justified capability relationships permitted.

Technology identities shall be globally canonical.

A design shall reference its technology, with any application-specific functional relationships explicitly distinguished from the technology's primary ownership.

### 4. Research ownership

Retain the recently implemented capability-driven discovery mechanism.

Complete the migration of research questions, findings and projects away from independently maintained need-based ownership.

Research shall have an explicit technical subject.

Needs and technical domains served shall be derived from the canonical relationships wherever possible.

Preserve original category assignments as historical migration information rather than a competing source of truth.

### 5. Validation

Invalid technology relationships shall cause rejection or quarantine.

An invalid or missing parent relationship shall not silently convert an engineering design into a technology.

Enforce record types, ownership, uniqueness and relationship integrity through database constraints wherever practicable, supplemented by API validation.

### 6. Architecture authority

Replace reliance on self-declared maintainer origin with an enforceable authority boundary.

Verify that autonomous workers cannot bypass the architecture lock through direct API or database access.

### 7. Production library integration

Continue resolving production library records to canonical technologies, designs, components, materials and processes.

Retain original imported records for provenance.

Do not allow the production library to remain an independently maintained technical taxonomy.

### 8. Engineering revisions

Establish an authoritative relationship between engineering designs and their versioned engineering packs, calculations, drawings, BOMs, reviews and physical validation records.

Do not duplicate the engineering file repository unnecessarily.

### 9. Migration and testing

Use additive, reversible migrations where practicable.

Take a verified backup before migrating.

Preserve stable identifiers, existing research, approvals, evidence, engineering files and historical decisions.

Implement positive and negative automated tests for technology inheritance, composition, canonical ownership, research subject relationships, invalid references, evidence inheritance and authenticated architecture changes.

Report actual database migration results and independently verifiable acceptance-test results.

Do not treat website changes as evidence that the underlying architecture has been implemented.

Do not initiate another general architecture redesign. Resolve these specific database implementation defects.
