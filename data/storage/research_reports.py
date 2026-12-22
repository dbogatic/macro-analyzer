"""Append-only PostgreSQL archive of source-attributed Macro Analyzer reports.

Independent of the archived forecast registry. Only a configured DATABASE_URL
enables persistence; failures must not interrupt in-memory report generation.
This module never logs or displays database URLs or raw connection exceptions.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
from hmac import compare_digest
import json
import math
from uuid import UUID, uuid4

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb


def archive_access_allowed(
    database_url: str | None,
    configured_token: str | None,
    submitted_token: str | None,
) -> bool:
    """Fail closed unless database and nonempty shared archive secret match."""
    return bool(
        database_url
        and configured_token
        and submitted_token
        and compare_digest(submitted_token, configured_token)
    )


SCHEMA_VERSION = 1
METHODOLOGY_VERSION = "macro-synthesis-v6"
REPORT_MODES = ("short", "long")
REPORT_METHODS = ("deterministic", "ai_draft", "deterministic_fallback")

# Names do not collide with legacy forecast_records or forecast_outcomes.
SCHEMA = """
CREATE TABLE IF NOT EXISTS research_reports (
    report_id UUID PRIMARY KEY,
    created_at_utc TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    prepared_at_utc TIMESTAMPTZ NOT NULL,
    report_mode TEXT NOT NULL CHECK (report_mode IN ('short', 'long')),
    report_method TEXT NOT NULL CHECK (
        report_method IN ('deterministic', 'ai_draft', 'deterministic_fallback')
    ),
    methodology_version TEXT NOT NULL,
    schema_version INTEGER NOT NULL,
    report_markdown TEXT NOT NULL CHECK (length(report_markdown) > 0),
    report_sha256 CHAR(64) NOT NULL,
    evidence_json JSONB NOT NULL,
    evidence_sha256 CHAR(64) NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_research_reports_created
    ON research_reports (created_at_utc DESC, report_id DESC);
CREATE OR REPLACE FUNCTION block_research_report_mutation()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'research reports are immutable; save a new report';
END;
$$;
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_trigger
        WHERE tgrelid = 'research_reports'::regclass
          AND tgname = 'block_research_report_update'
          AND NOT tgisinternal
    ) THEN
        CREATE TRIGGER block_research_report_update
        BEFORE UPDATE OR DELETE ON research_reports
        FOR EACH ROW EXECUTE FUNCTION block_research_report_mutation();
    END IF;
END;
$$;
"""


def _json_safe(value):
    """Stable evidence snapshot; unavailable nonfinite observations become null."""
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, (datetime,)):
        return value.isoformat()
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


def _prepared_at(evidence: dict) -> datetime:
    value = evidence.get("prepared_at_utc")
    if not isinstance(value, str):
        raise ValueError("Report evidence must include a preparation timestamp.")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError("Invalid report preparation timestamp.") from None
    if parsed.tzinfo is None:
        raise ValueError("Report preparation timestamp must include a UTC offset.")
    return parsed.astimezone(timezone.utc)


def _serialize_evidence(evidence: dict) -> tuple[dict, str]:
    if not isinstance(evidence, dict):
        raise TypeError("Structured evidence must be a dictionary.")
    clean = _json_safe(evidence)
    canonical = json.dumps(
        clean, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        allow_nan=False,
    )
    return clean, sha256(canonical.encode("utf-8")).hexdigest()


def _row(row: dict) -> dict:
    out = dict(row)
    if "report_id" in out:
        out["report_id"] = str(out["report_id"])
    for key in ("created_at_utc", "prepared_at_utc"):
        if isinstance(out.get(key), datetime):
            out[key] = out[key].astimezone(timezone.utc).isoformat()
    return out


class PostgresResearchReportStore:
    """Per-operation connections; no long-lived connection or secret in UI."""

    def __init__(self, dsn: str):
        if not isinstance(dsn, str) or not dsn.startswith(
            ("postgresql://", "postgres://")
        ):
            raise ValueError("DATABASE_URL must be a PostgreSQL connection URL.")
        self._dsn = dsn
        self._initialized = False

    def _connect(self):
        return psycopg.connect(
            self._dsn, row_factory=dict_row, connect_timeout=5,
        )

    def initialize(self) -> None:
        """Creates *only* the research-report table and its immutability guard."""
        if self._initialized:
            return
        with self._connect() as conn:
            conn.execute(SCHEMA)
        self._initialized = True

    def save_report(
        self, *, report_markdown: str, evidence: dict,
        mode: str, method: str, report_id: str | None = None,
    ) -> str:
        """Atomically insert one original report; never update an earlier record.

        A caller-supplied UUID is useful for retry deduplication: repeating the
        same ID is rejected by the database rather than overwriting history.
        """
        if mode not in REPORT_MODES:
            raise ValueError("Unsupported research report mode.")
        if method not in REPORT_METHODS:
            raise ValueError("Unsupported research report method.")
        if not isinstance(report_markdown, str) or not report_markdown.strip():
            raise ValueError("Report content cannot be empty.")
        if len(report_markdown.encode("utf-8")) > 2_000_000:
            raise ValueError("Report exceeds the 2 MB storage limit.")
        prepared_at = _prepared_at(evidence)
        clean, evidence_hash = _serialize_evidence(evidence)
        ident = UUID(report_id) if report_id is not None else uuid4()
        report_hash = sha256(report_markdown.encode("utf-8")).hexdigest()

        self.initialize()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO research_reports (
                    report_id, prepared_at_utc, report_mode, report_method,
                    methodology_version, schema_version, report_markdown,
                    report_sha256, evidence_json, evidence_sha256
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
                )
                """,
                (
                    ident, prepared_at, mode, method, METHODOLOGY_VERSION,
                    SCHEMA_VERSION, report_markdown, report_hash,
                    Jsonb(clean), evidence_hash,
                ),
            )
        return str(ident)

    def list_reports(self, *, limit: int = 50) -> list[dict]:
        """Return only metadata, without pulling report text or full evidence."""
        if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 100:
            raise ValueError("History limit must be between 1 and 100.")
        self.initialize()
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT report_id, created_at_utc, prepared_at_utc,
                       report_mode, report_method, methodology_version,
                       schema_version, report_sha256, evidence_sha256,
                       COALESCE(evidence_json->>'origin', 'manual') AS origin
                FROM research_reports
                ORDER BY created_at_utc DESC, report_id DESC
                LIMIT %s
                """,
                (limit,),
            ).fetchall()
        return [_row(r) for r in rows]

    def previous_report(self, prepared_at: datetime) -> dict | None:
        """Load the most recently prepared earlier snapshot, with integrity checks."""
        self.initialize()
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT report_id FROM research_reports
                WHERE prepared_at_utc < %s
                ORDER BY prepared_at_utc DESC, created_at_utc DESC, report_id DESC
                LIMIT 1
                """,
                (prepared_at,),
            ).fetchone()
        return self.get_report(str(row["report_id"])) if row else None

    def get_report(self, report_id: str) -> dict | None:
        """Read an immutable report and validate both content checksums."""
        ident = UUID(report_id)
        self.initialize()
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT report_id, created_at_utc, prepared_at_utc,
                       report_mode, report_method, methodology_version,
                       schema_version, report_markdown, report_sha256,
                       evidence_json, evidence_sha256
                FROM research_reports WHERE report_id = %s
                """,
                (ident,),
            ).fetchone()
        if row is None:
            return None
        result = _row(row)
        _, evidence_hash = _serialize_evidence(result["evidence_json"])
        report_hash = sha256(result["report_markdown"].encode("utf-8")).hexdigest()
        if (evidence_hash != result["evidence_sha256"].strip() or
                report_hash != result["report_sha256"].strip()):
            raise ValueError("Saved report failed content-integrity checks.")
        return result
