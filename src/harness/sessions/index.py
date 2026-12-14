"""Layer 1 SQLite WAL + FTS5 cross-session indexer and search query contracts."""

from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
from typing import Literal

from pydantic import Field

from harness.types import (
    DreamId,
    FrozenModel,
    SessionId,
    SqlScalar,
    ToolCallId,
)


class SessionSummaryRow(FrozenModel):
    """Indexed top-level metadata row in the sessions table."""

    session_id: SessionId
    cwd: Path | None = None
    repository: str | None = None
    branch: str | None = None
    summary: str | None = None
    model_id: str | None = None
    created_at: datetime
    updated_at: datetime
    dreamed_at: datetime | None = None


class SessionTurnRow(FrozenModel):
    """Indexed user/assistant exchange row in the turns table."""

    session_id: SessionId
    turn_index: int
    user_message: str
    assistant_response: str
    timestamp: datetime


class CheckpointRow(FrozenModel):
    """Indexed compaction checkpoint summary row in the checkpoints table."""

    session_id: SessionId
    checkpoint_number: int
    title: str
    overview: str
    created_at: datetime


class SessionFileTouch(FrozenModel):
    """Indexed file modification record in the session_files table."""

    session_id: SessionId
    file_path: str
    tool_name: Literal["edit", "create", "write", "apply_patch"]
    turn_index: int
    first_seen_at: datetime


class SessionRefRow(FrozenModel):
    """Indexed commit, pull-request, or issue link in the session_refs table."""

    session_id: SessionId
    ref_type: Literal["commit", "pr", "issue"]
    ref_value: str
    turn_index: int
    created_at: datetime


class ToolExecutionRow(FrozenModel):
    """Indexed tool invocation telemetry row in the tool_executions table."""

    session_id: SessionId
    tool_call_id: ToolCallId
    tool_name: str
    duration_ms: int
    success: bool
    error_code: str | None = None
    started_at: datetime


class SessionSearchQuery(FrozenModel):
    """Structured + FTS5 BM25 query parameters across historical sessions."""

    text_query: str | None = None
    repository: str | None = None
    touched_file: str | None = None
    ref_type: Literal["commit", "pr", "issue"] | None = None
    ref_value: str | None = None
    since: datetime | None = None
    limit: int = Field(default=20, ge=1, le=200)


class SessionSearchHit(FrozenModel):
    """Ranked BM25 match returned by CrossSessionIndex.search."""

    session_id: SessionId
    repository: str | None = None
    summary: str | None = None
    turn_index: int | None = None
    bm25_score: float
    snippet: str
    updated_at: datetime


class ReadOnlySqlResult(FrozenModel):
    """Bounded tabular result returned to the session_store_sql tool."""

    columns: tuple[str, ...]
    rows: tuple[tuple[SqlScalar, ...], ...]
    truncated: bool = False


class IndexSyncStats(FrozenModel):
    """Metrics produced by incremental events.jsonl ingestion."""

    sessions_scanned: int
    sessions_updated: int
    turns_indexed: int
    duration_ms: float


class SessionSearchToolArgs(FrozenModel):
    """Agent-facing input schema for the session_search custom tool."""

    query: str
    repository: str | None = None
    touched_file: str | None = None
    days: int = Field(default=30, ge=1, le=3650)
    limit: int = Field(default=10, ge=1, le=50)


class SessionSqlToolArgs(FrozenModel):
    """Agent-facing input schema for the read-only session_store_sql custom tool."""

    description: str
    query: str


class CrossSessionIndex:
    """Maintains ~/.harness/session_index.db over Copilot session-state directories."""

    def __init__(self, db_path: Path) -> None:
        raise NotImplementedError

    async def initialize(self) -> None:
        """Create WAL tables, indices, and FTS5 virtual tables if absent."""
        raise NotImplementedError

    async def sync_incremental(self, state_root: Path) -> IndexSyncStats:
        """Incrementally ingest new events.jsonl bytes and checkpoints since last offset."""
        raise NotImplementedError

    async def search(self, query: SessionSearchQuery) -> list[SessionSearchHit]:
        """Execute a combined relational filter and FTS5 BM25 search."""
        raise NotImplementedError

    async def query_sql(
        self,
        sql: str,
        *,
        params: Sequence[SqlScalar] = (),
        row_limit: int = 500,
    ) -> ReadOnlySqlResult:
        """Execute a single read-only SELECT/WITH query over the session index."""
        raise NotImplementedError

    async def get_session_turns(self, session_id: SessionId) -> list[SessionTurnRow]:
        """Load ordered turns for a specific indexed session."""
        raise NotImplementedError

    async def list_undreamed_sessions(
        self,
        *,
        repository: str | None = None,
        limit: int = 50,
    ) -> list[SessionSummaryRow]:
        """Return sessions where dreamed_at IS NULL ordered chronologically."""
        raise NotImplementedError

    async def mark_sessions_dreamed(
        self,
        session_ids: Sequence[SessionId],
        dream_id: DreamId,
        dreamed_at: datetime,
    ) -> int:
        """Stamp dreamed_at on sessions consolidated by a completed Dream run."""
        raise NotImplementedError

    async def close(self) -> None:
        """Flush WAL checkpoints and close SQLite connections."""
        raise NotImplementedError
