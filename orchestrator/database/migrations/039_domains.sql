-- Three technical domains (maintainer 2026-12-27, Phase 1 of the programme): the six
-- domains of 2026-12-14 left 41 approved capabilities, and the 130 technologies filed
-- under them, with no technical domain: food and farming, water and sanitation, and
-- buildings had none. Like the others, a domain classifies capabilities, never a
-- programme of research. Re-run at every deploy: it only creates what is missing.
INSERT INTO need_categories (layer, name, scope, track)
SELECT NULL, v.name, v.scope, 'domain'
FROM (VALUES
    ('Agriculture and food',
     'Soil, crop and livestock production, aquaculture, food processing, preservation and storage.'),
    ('Water and sanitation',
     'Water supply, treatment, storage and distribution; sanitation, hygiene and wastewater.'),
    ('Buildings and construction',
     'Site works, foundations, structures and building envelopes, with their moisture, heat and air control.')
) AS v(name, scope)
WHERE NOT EXISTS (SELECT 1 FROM need_categories c WHERE c.name = v.name);
