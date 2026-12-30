-- OPlague Framework Stack v1 - optional PostgreSQL evidence ledger.
-- Requires PostgreSQL 15+ and pgcrypto. This schema is not required by the desktop app.

CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE SCHEMA IF NOT EXISTS oplague_frameworks;

CREATE TABLE IF NOT EXISTS oplague_frameworks.evidence_cases (
    case_id          text PRIMARY KEY,
    schema_id        text NOT NULL DEFAULT 'oplague.gfar-case.v1'
                     CHECK (schema_id = 'oplague.gfar-case.v1'),
    created_at       timestamptz NOT NULL DEFAULT now(),
    last_sequence    bigint NOT NULL DEFAULT 0 CHECK (last_sequence BETWEEN 0 AND 4096),
    head_hash        char(64) NOT NULL DEFAULT repeat('0', 64)
                     CHECK (head_hash ~ '^[0-9a-f]{64}$'),
    CHECK (case_id ~ '^[A-Za-z0-9._-]{1,96}$')
);

CREATE TABLE IF NOT EXISTS oplague_frameworks.evidence_entries (
    case_id              text NOT NULL
                         REFERENCES oplague_frameworks.evidence_cases(case_id)
                         ON DELETE RESTRICT,
    sequence_no          bigint NOT NULL CHECK (sequence_no > 0),
    previous_hash        char(64) NOT NULL CHECK (previous_hash ~ '^[0-9a-f]{64}$'),
    payload              jsonb NOT NULL CHECK (jsonb_typeof(payload) = 'object'),
    payload_canonical    text NOT NULL CHECK (octet_length(payload_canonical) <= 1048576),
    entry_hash           char(64) NOT NULL CHECK (entry_hash ~ '^[0-9a-f]{64}$'),
    recorded_at          timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (case_id, sequence_no),
    CHECK (payload_canonical::jsonb = payload),
    CHECK (COALESCE(payload ->> 'schema' = 'oplague.frameworks.v1', false))
);

CREATE OR REPLACE FUNCTION oplague_frameworks.guard_evidence_append()
RETURNS trigger
LANGUAGE plpgsql
AS $$
DECLARE
    expected_sequence bigint;
    expected_previous char(64);
    calculated_hash text;
BEGIN
    -- Lock the case head so concurrent appenders cannot fork one case silently.
    SELECT last_sequence + 1, head_hash
      INTO expected_sequence, expected_previous
      FROM oplague_frameworks.evidence_cases
     WHERE case_id = NEW.case_id
     FOR UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'unknown evidence case: %', NEW.case_id
            USING ERRCODE = 'foreign_key_violation';
    END IF;

    IF NEW.sequence_no <> expected_sequence THEN
        RAISE EXCEPTION 'non-contiguous evidence sequence: expected %, got %',
            expected_sequence, NEW.sequence_no
            USING ERRCODE = 'check_violation';
    END IF;

    IF NEW.previous_hash <> expected_previous THEN
        RAISE EXCEPTION 'evidence chain head mismatch'
            USING ERRCODE = 'check_violation';
    END IF;

    IF NEW.payload_canonical::jsonb <> NEW.payload THEN
        RAISE EXCEPTION 'canonical payload does not match JSONB payload'
            USING ERRCODE = 'check_violation';
    END IF;

    calculated_hash := encode(
        digest(
            convert_to(
                NEW.sequence_no::text || E'\n' ||
                NEW.previous_hash::text || E'\n' ||
                NEW.payload_canonical,
                'UTF8'
            ),
            'sha256'
        ),
        'hex'
    );

    IF calculated_hash <> NEW.entry_hash::text THEN
        RAISE EXCEPTION 'evidence entry digest mismatch'
            USING ERRCODE = 'check_violation';
    END IF;

    UPDATE oplague_frameworks.evidence_cases
       SET last_sequence = NEW.sequence_no,
           head_hash = NEW.entry_hash
     WHERE case_id = NEW.case_id;

    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS evidence_entries_append_guard
    ON oplague_frameworks.evidence_entries;
CREATE TRIGGER evidence_entries_append_guard
BEFORE INSERT ON oplague_frameworks.evidence_entries
FOR EACH ROW EXECUTE FUNCTION oplague_frameworks.guard_evidence_append();

CREATE OR REPLACE FUNCTION oplague_frameworks.reject_evidence_mutation()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
    RAISE EXCEPTION 'evidence entries are append-only'
        USING ERRCODE = 'read_only_sql_transaction';
END;
$$;

DROP TRIGGER IF EXISTS evidence_entries_no_update
    ON oplague_frameworks.evidence_entries;
CREATE TRIGGER evidence_entries_no_update
BEFORE UPDATE OR DELETE ON oplague_frameworks.evidence_entries
FOR EACH ROW EXECUTE FUNCTION oplague_frameworks.reject_evidence_mutation();

DROP TRIGGER IF EXISTS evidence_entries_no_truncate
    ON oplague_frameworks.evidence_entries;
CREATE TRIGGER evidence_entries_no_truncate
BEFORE TRUNCATE ON oplague_frameworks.evidence_entries
FOR EACH STATEMENT EXECUTE FUNCTION oplague_frameworks.reject_evidence_mutation();

CREATE INDEX IF NOT EXISTS evidence_entries_recorded_at_idx
    ON oplague_frameworks.evidence_entries (recorded_at DESC);

COMMENT ON SCHEMA oplague_frameworks IS
    'Optional local GFAR ledger; hash chaining is integrity linkage, not a signature.';
COMMENT ON TABLE oplague_frameworks.evidence_entries IS
    'Append-only JSON evidence entries. Payload bytes are supplied by the trusted caller as canonical UTF-8 JSON.';
