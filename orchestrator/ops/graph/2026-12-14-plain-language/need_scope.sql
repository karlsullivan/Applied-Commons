-- Need descriptions (maintainer review 2026-12-14): concise, durable and
-- independent of the projects catalogued. Four of the 18 change; names stay.
-- Run as karl: docker exec -i ac-postgres psql -v ON_ERROR_STOP=1 -U $U -d $DB < need_scope.sql
-- Rollback: need_scope_rollback.sql (written below as comments, applied the same way).
BEGIN;
UPDATE need_categories SET scope = 'Protection from injury, violence and hazardous environments.'
 WHERE name = 'Personal safety and protection'
   AND scope = 'Protection from injury, violence and hazardous environments; humanitarian hazard detection.';
UPDATE need_categories SET scope = 'Making meaningful choices and having control over one''s own life, work and means of providing for oneself.'
 WHERE name = 'Autonomy and self-determination'
   AND scope = 'Making meaningful choices, exercising control over daily life, and the productive capability to make, repair and provide for oneself and others.';
UPDATE need_categories SET scope = 'Prevention, access to care, treatment and rehabilitation, including maternal, infant and early-life care, and access to medicines.'
 WHERE name = 'Physical and mental health'
   AND scope LIKE 'Prevention, access to care, treatment and rehabilitation; reproductive health,%';
UPDATE need_categories SET scope = 'Clean air, water, soil and surroundings, healthy ecosystems and adaptation to a changing climate.'
 WHERE name = 'Healthy living environment'
   AND scope LIKE 'Clean air, water, soil and surroundings: pollution reduction,%';
SELECT name, scope FROM need_categories WHERE name IN ('Personal safety and protection',
  'Autonomy and self-determination', 'Physical and mental health', 'Healthy living environment');
COMMIT;
