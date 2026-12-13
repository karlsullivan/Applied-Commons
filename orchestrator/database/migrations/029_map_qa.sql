-- Capability-map QA release (maintainer instruction 2026-12-13).
--
-- capability_dependencies.phase: when a dependency applies, so building a
-- capability is told apart from running, maintaining, supplying, permitting,
-- staffing and recovering it ('' = not stated). A capability that can be
-- built locally but not maintained without a proprietary part shows it here.
--
-- Everything else in the release lives in JSON already stored: needs.map
-- (levels with structured definitions, PER sets, node coverage, the site
-- profile reference; rules with all/any/if/per) and capabilities.routes
-- (comparison parameters with value states), validated by graph.MapIn and
-- graph.RouteIn, and evaluated by acceptance.py.
-- Idempotent: deploys re-run every migration.
ALTER TABLE capability_dependencies ADD COLUMN IF NOT EXISTS phase TEXT NOT NULL DEFAULT '';
ALTER TABLE capability_dependencies DROP CONSTRAINT IF EXISTS capability_dependencies_phase_check;
ALTER TABLE capability_dependencies ADD CONSTRAINT capability_dependencies_phase_check
    CHECK (phase IN ('', 'establishment', 'construction', 'operating', 'maintenance',
                     'consumable', 'regulatory', 'competency', 'emergency'));
