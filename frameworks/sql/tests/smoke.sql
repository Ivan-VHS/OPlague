INSERT INTO oplague_frameworks.evidence_cases (case_id)
VALUES ('framework-smoke');

WITH evidence AS (
    SELECT
      '{"capturedAt":"2026-12-10T08:00:00.0000000+00:00","hardwareId":null,"kind":"device.snapshot","payloadBytes":64,"provider":"OPlague","schema":"oplague.frameworks.v1","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","sourceId":"pnp.inventory","subject":"fixture","validationState":"valid"}'::text AS canonical
),
hashed AS (
    SELECT canonical,
      encode(digest(convert_to(
        '1' || E'\n' || repeat('0', 64) || E'\n' || canonical,
        'UTF8'), 'sha256'), 'hex') AS entry_hash
    FROM evidence
)
INSERT INTO oplague_frameworks.evidence_entries (
    case_id, sequence_no, previous_hash, payload, payload_canonical, entry_hash
)
SELECT
    'framework-smoke', 1, repeat('0', 64), canonical::jsonb, canonical, entry_hash
FROM hashed;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM oplague_frameworks.evidence_cases
        WHERE case_id = 'framework-smoke'
          AND last_sequence = 1
          AND head_hash = '836e648c8ce71d641b42e1d2b7093f1e49817fc5feecde04b07ca2dd930a4cbe'
          AND head_hash = (
              SELECT entry_hash::text
              FROM oplague_frameworks.evidence_entries
              WHERE case_id = 'framework-smoke' AND sequence_no = 1
          )
    ) THEN
        RAISE EXCEPTION 'GFAR case head did not advance';
    END IF;
END;
$$;


-- Entry rows reject all destructive mutation paths.
DO $$
BEGIN
    BEGIN
        UPDATE oplague_frameworks.evidence_entries
           SET payload = payload
         WHERE case_id = 'framework-smoke' AND sequence_no = 1;
        RAISE EXCEPTION 'evidence UPDATE unexpectedly succeeded';
    EXCEPTION WHEN SQLSTATE '25006' THEN
        NULL;
    END;

    BEGIN
        DELETE FROM oplague_frameworks.evidence_entries
         WHERE case_id = 'framework-smoke' AND sequence_no = 1;
        RAISE EXCEPTION 'evidence DELETE unexpectedly succeeded';
    EXCEPTION WHEN SQLSTATE '25006' THEN
        NULL;
    END;

    BEGIN
        TRUNCATE TABLE oplague_frameworks.evidence_entries;
        RAISE EXCEPTION 'evidence TRUNCATE unexpectedly succeeded';
    EXCEPTION WHEN SQLSTATE '25006' THEN
        NULL;
    END;
END;
$$;
