-- Manufacturing dependencies (maintainer 2026-12-27, Phase 2). A design, like
-- a technology, can be manufactured with, composed of, enabled by (to
-- operate) and maintained with technologies. Manufactured-with edges sharing a
-- route are one way to make it; different routes are alternatives ('' = its
-- only route). A composed-of edge may name a route too: the part is in the
-- technology only on that route (maintainer 2026-12-28; changed here, not in a
-- later file, because every deploy runs each migration again in order). The
-- related end is always a technology; alternative-to stays between technologies.
ALTER TABLE technology_relations ADD COLUMN IF NOT EXISTS route TEXT NOT NULL DEFAULT '';
ALTER TABLE technology_relations DROP CONSTRAINT IF EXISTS technology_relations_technology_id_related_id_kind_key;
CREATE UNIQUE INDEX IF NOT EXISTS technology_relations_edge
    ON technology_relations (technology_id, related_id, kind, route);
ALTER TABLE technology_relations DROP CONSTRAINT IF EXISTS technology_relations_route_check;
ALTER TABLE technology_relations ADD CONSTRAINT technology_relations_route_check
    CHECK (route ~ '^[a-z0-9-]{0,40}$' AND (route = '' OR kind IN ('manufactured-with', 'composed-of')));

CREATE OR REPLACE FUNCTION technology_relations_rules() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM implementations t WHERE t.id = NEW.related_id AND t.kind = 'technology')
       OR NOT EXISTS (SELECT 1 FROM implementations t WHERE t.id = NEW.technology_id
                      AND (t.kind = 'technology' OR (t.kind = 'design' AND NEW.kind <> 'alternative-to'))) THEN
        RAISE EXCEPTION 'relation %: the related end must be a technology, the other a technology or (but for alternative-to) a design', NEW.kind
            USING ERRCODE = 'check_violation';
    END IF;
    IF NEW.kind = 'composed-of' AND NEW.status = 'active' AND EXISTS (
        WITH RECURSIVE down(id) AS (
            SELECT NEW.related_id
            UNION
            SELECT r.related_id FROM technology_relations r JOIN down ON r.technology_id = down.id
            WHERE r.kind = 'composed-of' AND r.status = 'active' AND r.id IS DISTINCT FROM NEW.id)
        SELECT 1 FROM down WHERE id = NEW.technology_id) THEN
        RAISE EXCEPTION 'relation composed-of: a technology cannot contain itself'
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;
