-- Modelagem relacional para rastreabilidade, deduplicação e SLA de coleta pública

CREATE TABLE IF NOT EXISTS sources (
  id              BIGSERIAL PRIMARY KEY,
  slug            TEXT NOT NULL UNIQUE,
  name            TEXT NOT NULL,
  category        TEXT NOT NULL,
  format_type     TEXT NOT NULL CHECK (format_type IN ('API REST', 'HTML', 'PDF')),
  base_url        TEXT NOT NULL,
  sla_minutes     INTEGER NOT NULL CHECK (sla_minutes > 0),
  schedule_cron   TEXT NOT NULL,
  skill_path      TEXT NOT NULL,
  status          TEXT NOT NULL CHECK (status IN ('production', 'in_review', 'needs_fix', 'degraded')),
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS quality_runs (
  id                  BIGSERIAL PRIMARY KEY,
  source_id           BIGINT NOT NULL REFERENCES sources(id) ON DELETE CASCADE,
  started_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  finished_at         TIMESTAMPTZ,
  total_documents     INTEGER NOT NULL DEFAULT 0,
  completeness_pct    NUMERIC(5,2) NOT NULL,
  duplicate_pct       NUMERIC(5,2) NOT NULL,
  p95_delay_minutes   NUMERIC(8,2) NOT NULL,
  text_quality_pct    NUMERIC(5,2) NOT NULL,
  gate_passed         BOOLEAN NOT NULL,
  failure_summary     TEXT
);

CREATE TABLE IF NOT EXISTS documents (
  id              BIGSERIAL PRIMARY KEY,
  source_id       BIGINT NOT NULL REFERENCES sources(id) ON DELETE CASCADE,
  quality_run_id  BIGINT REFERENCES quality_runs(id),
  external_id     TEXT NOT NULL,
  title           TEXT NOT NULL,
  document_type   TEXT NOT NULL,
  organ           TEXT NOT NULL,
  published_at    TIMESTAMPTZ NOT NULL,
  collected_at    TIMESTAMPTZ NOT NULL,
  source_url      TEXT NOT NULL,
  body_text       TEXT NOT NULL,
  content_hash    CHAR(16) NOT NULL,
  needs_ocr       BOOLEAN NOT NULL DEFAULT FALSE,
  ai_enriched_at  TIMESTAMPTZ,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_documents_source_external UNIQUE (source_id, external_id)
);

CREATE INDEX IF NOT EXISTS idx_documents_content_hash ON documents (source_id, content_hash);
CREATE INDEX IF NOT EXISTS idx_documents_published_at ON documents (source_id, published_at DESC);
CREATE INDEX IF NOT EXISTS idx_documents_ai_queue ON documents (ai_enriched_at) WHERE ai_enriched_at IS NULL;
