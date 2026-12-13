-- Capability maps (maintainer handovers 2026-12-13, waves 1 and 2): a need
-- record becomes a full map, without a second graph.
--
-- needs.map: the map's scope, thresholds with their basis and acceptance
-- method, its nodes (handover keys onto canonical capabilities), the
-- ALL/ANY service rules, bootstrap sequence, external dependencies,
-- bottlenecks, validation plan and safety boundary (graph.MapIn).
-- capabilities.routes: the ways a capability can be had (manual, purchase,
-- hire or service, shared, restore, fabricate, practice), each optionally
-- pointing at an implementation or an AC engineering pack. Routes are not
-- designs: designs stay implementations.
-- capability_dependencies.any_group: edges of one capability sharing a
-- group are alternatives (ANY); other edges are all required (ALL).
-- capability_dependencies.condition: the route or situation a requirement
-- applies to ('' = always).
-- kind 'feedback': a production or exchange loop; it never counts as a
-- dependency, so it may close a cycle; 'requires' edges may not.
-- library_tasks kinds: 'capability-gap' (desk research on a map node, for
-- AC's research workers) and 'field-work' (observations, surveys and pilots
-- a person does). A task holds back until detail.active is true and the
-- tasks in detail.depends_on are closed.
-- Idempotent: deploys re-run every migration.
ALTER TABLE needs ADD COLUMN IF NOT EXISTS map JSONB NOT NULL DEFAULT '{}'::jsonb;
ALTER TABLE capabilities ADD COLUMN IF NOT EXISTS routes JSONB NOT NULL DEFAULT '[]'::jsonb;
ALTER TABLE capability_dependencies ADD COLUMN IF NOT EXISTS any_group TEXT NOT NULL DEFAULT '';
ALTER TABLE capability_dependencies ADD COLUMN IF NOT EXISTS condition TEXT NOT NULL DEFAULT '';
ALTER TABLE capability_dependencies DROP CONSTRAINT IF EXISTS capability_dependencies_kind_check;
ALTER TABLE capability_dependencies ADD CONSTRAINT capability_dependencies_kind_check
    CHECK (kind IN ('requires', 'benefits-from', 'feedback'));
ALTER TABLE library_tasks DROP CONSTRAINT IF EXISTS library_tasks_kind_check;
ALTER TABLE library_tasks ADD CONSTRAINT library_tasks_kind_check CHECK (kind IN (
    'design-audit', 'reconcile', 'interface', 'dependency', 'enterprise-evidence',
    'discovery', 'bootstrap-cycle', 'scope', 'licence', 'change-review', 'conflict',
    'missing', 'capability-gap', 'field-work'));
