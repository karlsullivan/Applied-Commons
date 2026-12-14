-- Taxonomy migration (Architecture, Taxonomy and Consolidation Directive,
-- maintainer 2026-12-14, sections 2 and 3): 18 human need categories and six
-- technical domains replace the 20 need categories and 12 enablers.
--
-- Nothing is deleted. A retired category keeps its row, id, briefs and
-- history (track 'retired', no layer, successor_id where one category takes
-- its records); its records move to the category that now holds them. A
-- project that leaves a category keeps it as a project_categories row with
-- the reason below, so its earlier classification stays traceable.
-- Technical domains classify knowledge; they never generate research
-- (main._focus_categories takes needs only).
--
-- Idempotent: deploys re-run every migration, and 004, 006 and 007 no longer
-- seed their categories once 'Healthy living environment' exists.

BEGIN;
DROP TABLE IF EXISTS tax_retire, tax_rename, tax_move, tax_maps, tax_names, tax_projects, tax_dest, tax_primary;

ALTER TABLE need_categories ADD COLUMN IF NOT EXISTS successor_id BIGINT
    REFERENCES need_categories(id);
ALTER TABLE need_categories DROP CONSTRAINT IF EXISTS need_categories_track_check;
UPDATE need_categories SET track = 'domain' WHERE track = 'enabler';

-- Retire first (layer cleared, so the renamed needs never share a layer
-- ordering with them), then rename.
CREATE TEMP TABLE tax_retire (name TEXT PRIMARY KEY, successor TEXT, note TEXT);
INSERT INTO tax_retire VALUES
    ('Reproductive and early-life needs', 'Physical and mental health',
     'Merged into Physical and mental health, which covers reproductive health, maternal care, infant health and early-life care.'),
    ('Continuity of essential services', NULL,
     'Continuity of essential services is a cross-cutting requirement, not a need. CM-CONTINUITY stays a shared capability map; its records moved to Personal safety and protection.'),
    ('Computing and open data', 'Information, computing and communications',
     'Merged into the technical domain Information, computing and communications.'),
    ('Mapping and geospatial', NULL,
     'Its records were classified under the technical domains Information, computing and communications; Measurement, instrumentation and control; and Transport and logistics.'),
    ('Cold chain and storage', NULL,
     'Its records were reclassified under Food and nutrition, Physical and mental health, and the technical domains Energy; Measurement, instrumentation and control; and Transport and logistics.'),
    ('Environment and climate', 'Healthy living environment',
     'Its records moved to the need Healthy living environment.'),
    ('Skills and know-how', 'Learning and competence',
     'Its records moved to the need Learning and competence.'),
    ('Finance and payments', 'Economic and livelihood security',
     'Its records moved to the need Economic and livelihood security.');

CREATE TEMP TABLE tax_rename (old TEXT PRIMARY KEY, new TEXT, scope TEXT);
INSERT INTO tax_rename VALUES
    ('Mobility and independent living', 'Mobility and independence', NULL),
    ('Environmental stability and resource security', 'Healthy living environment',
     'Clean air, water, soil and surroundings: pollution reduction, healthy ecosystems, climate adaptation and secure access to the resources other needs depend on.'),
    ('Communication and relationships', 'Relationships and communication', NULL),
    ('Learning, competence and achievement', 'Learning and competence',
     'Education, practical skills and know-how, and the confidence to use them.'),
    ('Autonomy and productive capability', 'Autonomy and self-determination',
     'Making meaningful choices, exercising control over daily life, and the productive capability to make, repair and provide for oneself and others.'),
    ('Fabrication and tools', 'Manufacturing and fabrication',
     'Machining, forming, joining, assembly, tooling, maintenance and repair.'),
    ('Materials and circularity', 'Materials and resource processing',
     'Resource extraction, material processing, metallurgy, timber conversion, recovery and recycling.'),
    ('Communications and information', 'Information, computing and communications',
     'Computing, software, networks, information storage and data exchange.'),
    ('Instrumentation and control', 'Measurement, instrumentation and control',
     'Metrology, sensing, analytical testing, automation and process control.');

UPDATE need_categories c SET name = r.new, scope = COALESCE(r.scope, c.scope)
FROM tax_rename r WHERE c.name = r.old;
UPDATE need_categories SET scope = 'Generation, storage, distribution, conversion and utilisation of energy.'
WHERE name = 'Energy' AND scope <> 'Generation, storage, distribution, conversion and utilisation of energy.';
UPDATE need_categories SET scope = 'Movement, handling, storage and distribution of materials and goods.'
WHERE name = 'Transport and logistics' AND scope <> 'Movement, handling, storage and distribution of materials and goods.';
UPDATE need_categories SET scope =
    'Prevention, access to care, treatment and rehabilitation; reproductive health, maternal care, infant health and early-life care; medicines, medicinal plants and herbal remedies. Traditional medicinal use is kept apart from demonstrated clinical effectiveness, and safety, evidence and regulatory requirements apply.'
WHERE name = 'Physical and mental health' AND scope NOT LIKE 'Prevention, access to care, treatment and rehabilitation;%';

UPDATE need_categories c
SET track = 'retired', layer = NULL,
    successor_id = (SELECT id FROM need_categories s WHERE s.name = r.successor),
    scope = 'Retired 2026-12-14 (taxonomy directive). ' || r.note || ' Earlier scope: ' || c.scope
FROM tax_retire r WHERE c.name = r.name AND c.track <> 'retired';

ALTER TABLE need_categories ADD CONSTRAINT need_categories_track_check
    CHECK (track IN ('need', 'domain', 'retired'));

-- Where each retired category's records go (Continuity: Personal safety and
-- protection, where CM-CONTINUITY is placed).
CREATE TEMP TABLE tax_move (old BIGINT PRIMARY KEY, new BIGINT NOT NULL);
INSERT INTO tax_move
SELECT c.id, COALESCE(c.successor_id, (SELECT id FROM need_categories WHERE name = 'Personal safety and protection'))
FROM need_categories c WHERE c.name = 'Continuity of essential services'
UNION ALL
SELECT c.id, c.successor_id FROM need_categories c WHERE c.track = 'retired' AND c.successor_id IS NOT NULL
ON CONFLICT DO NOTHING;

-- Capability maps belong to needs (Need -> Capability map): the twelve maps
-- held by an enabler or a retired category are placed under a need.
-- also_serves keeps the other categories each map serves, by their new names.
CREATE TEMP TABLE tax_maps (key TEXT PRIMARY KEY, need TEXT NOT NULL);
INSERT INTO tax_maps VALUES
    ('CM-MAINTENANCE', 'Autonomy and self-determination'),
    ('CM-WORKSHOP', 'Autonomy and self-determination'),
    ('CM-TIMBER', 'Autonomy and self-determination'),
    ('CM-CONTINUITY', 'Personal safety and protection'),
    ('CM-MOBILITY', 'Mobility and independence'),
    ('CM-ELECTRIC', 'Shelter and thermal comfort'),
    ('CM-EXCHANGE', 'Economic and livelihood security'),
    ('CM-SKILLS', 'Learning and competence'),
    ('CM-SOIL', 'Food and nutrition'),
    ('CM-PRESERVE', 'Food and nutrition'),
    ('CM-COMMS', 'Relationships and communication'),
    ('CM-MATERIALS', 'Healthy living environment');

-- A capability on one of these maps keeps the technical domain the map was
-- filed under, as a classification link (no need).
INSERT INTO capability_links (capability_id, category_id, need_id, relevance, note, state, status)
SELECT DISTINCT l.capability_id, l.category_id, NULL::bigint, 'supporting',
       'Technical domain (taxonomy migration 2026-12-14)', 'INFERRED', 'active'
FROM capability_links l JOIN needs n ON n.id = l.need_id
JOIN need_categories c ON c.id = l.category_id AND c.track = 'domain'
JOIN tax_maps m ON m.key = n.map->>'key'
WHERE l.status = 'active'
ON CONFLICT DO NOTHING;

UPDATE needs n SET category_id = c.id, revision = nextval('graph_revision'), updated_at = NOW()
FROM tax_maps m, need_categories c
WHERE n.map->>'key' = m.key AND c.name = m.need AND n.category_id <> c.id;

-- A link made for a map follows the map's need.
UPDATE capability_links l SET category_id = n.category_id, revision = nextval('graph_revision')
FROM needs n
WHERE n.id = l.need_id AND l.category_id <> n.category_id
  AND NOT EXISTS (SELECT 1 FROM capability_links d WHERE d.capability_id = l.capability_id
                  AND d.category_id = n.category_id AND d.need_id = l.need_id);

-- Other links of retired categories go to the category taking their records;
-- one already there makes the old one redundant (rejected, kept).
UPDATE capability_links l SET category_id = m.new, revision = nextval('graph_revision')
FROM tax_move m
WHERE l.category_id = m.old
  AND NOT EXISTS (SELECT 1 FROM capability_links d WHERE d.capability_id = l.capability_id
                  AND d.category_id = m.new AND COALESCE(d.need_id, 0) = COALESCE(l.need_id, 0));
UPDATE capability_links l SET category_id = c.id, revision = nextval('graph_revision')
FROM need_categories o, need_categories c
WHERE l.category_id = o.id AND o.name = 'Cold chain and storage' AND c.name = 'Food and nutrition'
  AND NOT EXISTS (SELECT 1 FROM capability_links d WHERE d.capability_id = l.capability_id
                  AND d.category_id = c.id AND COALESCE(d.need_id, 0) = COALESCE(l.need_id, 0));
UPDATE capability_links l SET status = 'rejected', revision = nextval('graph_revision'),
    note = btrim(l.note || ' Duplicate after the taxonomy migration of 2026-12-14.')
FROM need_categories c
WHERE c.id = l.category_id AND c.track = 'retired' AND l.status <> 'rejected';

-- The library's reconciled links to a retired category go the same way.
UPDATE library_links l SET target_id = m.new,
    note = btrim(COALESCE(l.note, '') || ' Moved from ' || o.name || ' by the taxonomy migration of 2026-12-14.')
FROM tax_move m JOIN need_categories o ON o.id = m.old
WHERE l.target_type = 'category' AND l.target_id = m.old AND l.status <> 'rejected'
  AND NOT EXISTS (SELECT 1 FROM library_links d WHERE d.record_id = l.record_id
                  AND d.target_type = 'category' AND d.target_id = m.new);
UPDATE library_links l SET target_id = c.id,
    note = btrim(COALESCE(l.note, '') || ' Moved from ' || o.name || ' by the taxonomy migration of 2026-12-14.')
FROM need_categories o, need_categories c
WHERE l.target_type = 'category' AND l.target_id = o.id AND l.status <> 'rejected'
  AND o.name = 'Cold chain and storage' AND c.name = 'Food and nutrition'
  AND NOT EXISTS (SELECT 1 FROM library_links d WHERE d.record_id = l.record_id
                  AND d.target_type = 'category' AND d.target_id = c.id);
UPDATE library_links l SET status = 'rejected', decided_by = 'taxonomy migration 2026-12-14',
    decided_at = NOW(), note = btrim(COALESCE(l.note, '') || ' Duplicate after the taxonomy migration of 2026-12-14.')
FROM need_categories c
WHERE l.target_type = 'category' AND c.id = l.target_id AND c.track = 'retired' AND l.status <> 'rejected';

-- Map text: category names in also_serves, by their new names; the
-- cross-cutting continuity requirement is no longer listed as a need.
CREATE TEMP TABLE tax_names (old TEXT PRIMARY KEY, new TEXT);
INSERT INTO tax_names SELECT old, new FROM tax_rename;
INSERT INTO tax_names SELECT r.name, r.successor FROM tax_retire r ON CONFLICT DO NOTHING;

-- A list of category names with each old name replaced (order kept, no
-- repeats, names without a successor dropped).
CREATE OR REPLACE FUNCTION pg_temp.tax_list(a jsonb) RETURNS jsonb LANGUAGE sql AS $$
    SELECT COALESCE(jsonb_agg(to_jsonb(v) ORDER BY o), '[]'::jsonb) FROM (
        SELECT DISTINCT ON (v) v, o FROM (
            SELECT COALESCE(t.new, e.s) AS v, e.o
            FROM jsonb_array_elements_text(a) WITH ORDINALITY e(s, o)
            LEFT JOIN tax_names t ON t.old = e.s
            WHERE t.old IS NULL OR t.new IS NOT NULL) x
        ORDER BY v, o) y
$$;

UPDATE needs n SET map = jsonb_set(n.map, '{also_serves}', pg_temp.tax_list(n.map->'also_serves')),
    revision = nextval('graph_revision'), updated_at = NOW()
WHERE jsonb_typeof(n.map->'also_serves') = 'array'
  AND EXISTS (SELECT 1 FROM jsonb_array_elements_text(n.map->'also_serves') s
              JOIN tax_names t ON t.old = s);

-- The needs a domain project serves, by their new names.
UPDATE projects p SET serves = pg_temp.tax_list(p.serves)
WHERE jsonb_typeof(p.serves) = 'array'
  AND EXISTS (SELECT 1 FROM jsonb_array_elements_text(p.serves) s JOIN tax_names t ON t.old = s);

-- Projects: the earlier primary category is kept as a listing.
INSERT INTO project_categories (project_id, category_id, reason)
SELECT p.id, p.category_id, 'primary category before the taxonomy migration of 2026-12-14'
FROM projects p JOIN need_categories c ON c.id = p.category_id AND c.track = 'retired'
ON CONFLICT DO NOTHING;

-- Cold chain and storage, and Mapping and geospatial, record by record.
CREATE TEMP TABLE tax_projects (code TEXT PRIMARY KEY, category TEXT NOT NULL);
INSERT INTO tax_projects VALUES
    ('c152-open-msupply-msf-medecins-sans-frontiere', 'Transport and logistics'),
    ('c152-zecc-pot-in-pot-refrigerator-zeer', 'Food and nutrition'),
    ('c152-openenergymonitor', 'Measurement, instrumentation and control'),
    ('c152-claythe3ed-solar-absorption-fridge', 'Food and nutrition'),
    ('c152-tespy-oemof', 'Energy'),
    ('c152-enaccess-opensolarcoolinghub-farmfreeze', 'Food and nutrition'),
    ('c152-mit-d-lab-coolveg-forced-air-evaporative', 'Food and nutrition'),
    ('c152-solar-cooling-engineering-solar-cold-roo', 'Food and nutrition'),
    ('c152-purdue-improved-crop-storage-pics', 'Food and nutrition'),
    ('c152-tekonline-open-source-vaccine-fridge-mon', 'Physical and mental health'),
    ('c152-oceanremote', 'Measurement, instrumentation and control'),
    ('c152-cellarwarden', 'Measurement, instrumentation and control'),
    ('c152-cchrc-passive-refrigeration-cold-climate', 'Food and nutrition'),
    ('c152-smartfridge-diy-smart-appliances', 'Measurement, instrumentation and control'),
    ('c152-refrigarator-saptarshidas578', 'Measurement, instrumentation and control'),
    ('c152-honeywell-cl15ae-evaporative-cooler-cont', 'Measurement, instrumentation and control'),
    ('c152-smartcool-iot-esmail-sarhadi', 'Measurement, instrumentation and control'),
    ('c152-ice-house-ice-harvesting-documented-loca', 'Food and nutrition'),
    ('c152-root-cellar-storage-cellar-monitoring-op', 'Food and nutrition'),
    ('c152-ehgs-mobile-mencorium-hermetic-maize-sto', 'Measurement, instrumentation and control'),
    ('c152-fridgetroll-gongloo', 'Measurement, instrumentation and control'),
    ('c152-lactic-fermentation-of-vegetables', 'Food and nutrition'),
    ('c152-usda-tested-home-canning-procedures', 'Food and nutrition'),
    ('c152-zeerbox-walk-in-evaporative-cooling-cham', 'Food and nutrition'),
    ('c152-atc-msu-solar-vaccine-refrigerator', 'Physical and mental health'),
    ('c152-verasol-iir-walk-in-cold-rooms-practitio', 'Food and nutrition'),
    ('c152-sce-gmbh-nspri-solar-walk-in-cold-room-c', 'Food and nutrition'),
    ('c152-usda-ice-houses-farmers-bulletin-public-', 'Food and nutrition'),
    ('c152-gifford-wood-how-to-harvest-ice-1912-pub', 'Food and nutrition'),
    ('c152-cd3wd-vita-grain-storage-iii-airtight-st', 'Food and nutrition'),
    ('c152-cd3wd-vita-passive-cooling-evaporative-t', 'Food and nutrition'),
    ('c153-open-data-kit-odk', 'Information, computing and communications'),
    ('c153-opendronemap-odm', 'Measurement, instrumentation and control'),
    ('c153-paparazzi-uav', 'Measurement, instrumentation and control'),
    ('c153-qfield-and-qfield-rapid-mapper', 'Information, computing and communications'),
    ('c153-hot-tasking-manager', 'Information, computing and communications'),
    ('c153-openaerialmap-oam', 'Information, computing and communications'),
    ('c153-rapid-rapid-editor-osm', 'Information, computing and communications'),
    ('c153-umap', 'Information, computing and communications'),
    ('c153-qgis', 'Information, computing and communications'),
    ('c153-inasafe', 'Information, computing and communications'),
    ('c153-geonode', 'Information, computing and communications'),
    ('c153-mergin-maps', 'Information, computing and communications'),
    ('c153-osmand', 'Transport and logistics'),
    ('c153-organic-maps', 'Transport and logistics'),
    ('c153-openstreetmap-osm', 'Information, computing and communications'),
    ('c153-overture-maps-foundation', 'Information, computing and communications'),
    ('c153-hot-fair-fair-humanitarian-openstreetmap', 'Information, computing and communications'),
    ('c153-opentopomap', 'Information, computing and communications');

CREATE TEMP TABLE tax_dest (project_id BIGINT PRIMARY KEY, new BIGINT NOT NULL);
INSERT INTO tax_dest
SELECT p.id, c.id FROM projects p JOIN tax_projects t ON t.code = p.code
JOIN need_categories c ON c.name = t.category
JOIN need_categories o ON o.id = p.category_id AND o.track = 'retired';
INSERT INTO tax_dest SELECT p.id, m.new FROM projects p JOIN tax_move m ON m.old = p.category_id
ON CONFLICT DO NOTHING;

-- A merged duplicate named like a record moving into its category gives up
-- that listing (kept in project_categories); a live record never does, so a
-- clash with one stops the migration.
INSERT INTO project_categories (project_id, category_id, reason)
SELECT q.id, q.category_id, 'primary category before the taxonomy migration of 2026-12-14'
FROM tax_dest d JOIN projects p ON p.id = d.project_id
JOIN projects q ON q.category_id = d.new AND lower(q.name) = lower(p.name) AND q.id <> p.id
WHERE q.status = 'merged'
ON CONFLICT DO NOTHING;
UPDATE projects q SET category_id = NULL
FROM tax_dest d JOIN projects p ON p.id = d.project_id
WHERE q.category_id = d.new AND lower(q.name) = lower(p.name) AND q.id <> p.id AND q.status = 'merged';

UPDATE projects p SET category_id = d.new FROM tax_dest d WHERE d.project_id = p.id;

-- A listing under a retired category also lists the project under the
-- category taking its records (not where it already is).
INSERT INTO project_categories (project_id, category_id, reason)
SELECT pc.project_id, m.new, 'listed under ' || o.name || ' before the taxonomy migration of 2026-12-14'
FROM project_categories pc JOIN tax_move m ON m.old = pc.category_id
JOIN need_categories o ON o.id = pc.category_id JOIN projects p ON p.id = pc.project_id
WHERE p.category_id <> m.new
ON CONFLICT DO NOTHING;

-- Map text that named a map's enabler says its domain or need instead.
CREATE TEMP TABLE tax_primary (key TEXT PRIMARY KEY, old TEXT NOT NULL, new TEXT NOT NULL);
INSERT INTO tax_primary VALUES
    ('CM-ELECTRIC', 'Energy (enabling)', 'Energy'),
    ('CM-WORKSHOP', 'Fabrication and tools (enabling); serves autonomy and productive capability',
     'Manufacturing and fabrication; serves autonomy and self-determination'),
    ('CM-TIMBER', 'Materials and circularity (enabling)', 'Materials and resource processing'),
    ('CM-COMMS', 'Communications and information (enabling)', 'Information, computing and communications'),
    ('CM-PRESERVE', 'Food and nutrition; enabling cold chain and storage', 'Food and nutrition');
UPDATE needs n SET map = jsonb_set(n.map, '{primary}', to_jsonb(t.new)),
    revision = nextval('graph_revision'), updated_at = NOW()
FROM tax_primary t WHERE n.map->>'key' = t.key AND n.map->>'primary' = t.old;

-- Draft modules name their category: mapping modules go to the information
-- domain and cold-chain modules to Food and nutrition.
UPDATE tax_names SET new = 'Information, computing and communications' WHERE old = 'Mapping and geospatial';
UPDATE tax_names SET new = 'Food and nutrition' WHERE old = 'Cold chain and storage';
UPDATE modules m SET domain = t.new FROM tax_names t WHERE t.old = m.domain AND t.new IS NOT NULL;
UPDATE modules SET spec = jsonb_set(spec, '{domains}', pg_temp.tax_list(spec->'domains'))
WHERE jsonb_typeof(spec->'domains') = 'array'
  AND EXISTS (SELECT 1 FROM jsonb_array_elements_text(spec->'domains') s JOIN tax_names t ON t.old = s);

-- Work queued for a technical domain or a retired category stops: domains
-- do not generate research. Discovery the maintainer asked for on an audit
-- gap (unit key ...:gap:...) is stopped the same way.
UPDATE jobs j SET status = 'cancelled', completed_at = NOW(),
    error = 'Stopped by the taxonomy migration of 2026-12-14: technical domains and retired categories do not generate research.'
FROM need_categories c
WHERE j.status = 'queued' AND j.input->>'category_id' = c.id::text AND c.track <> 'need'
  AND j.job_type IN ('need-brief', 'candidate-discovery', 'need-progress', 'module-synthesis');

-- Jobs not yet finished carry the new track name.
UPDATE jobs SET input = jsonb_set(input, '{track}', '"domain"')
WHERE status IN ('queued', 'running') AND input->>'track' = 'enabler';

DROP FUNCTION pg_temp.tax_list(jsonb);
DROP TABLE tax_retire, tax_rename, tax_move, tax_maps, tax_names, tax_projects, tax_dest, tax_primary;
COMMIT;
