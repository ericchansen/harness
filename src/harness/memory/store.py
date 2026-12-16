"""Layer 1 secret-guarded MemoryStore facade backed by open-source Mem0 (`mem0ai`)."""

from collections.abc import Sequence
from pathlib import Path
from typing import Self

from pydantic import Field

from harness.config import MemorySettings
from harness.memory.backends import (
    MemoryBackendProtocol,
    MemoryHistoryEntry,
    MemoryRecord,
)
from harness.types import DreamId, FrozenModel, MemoryId, MemoryScope, SessionId


class SecretScanFailure(Exception):
    """Raised when a candidate memory write matches credential or secret patterns."""

    def __init__(self, rule_name: str, message: str) -> None:
        super().__init__(message)
        self.rule_name = rule_name


class MemoryWriteRequest(FrozenModel):
    """Incremental fact or note submitted during a session or pre-compaction flush."""

    scope: MemoryScope
    subject: str
    fact: str
    citations: tuple[str, ...] = Field(min_length=1)
    pinned: bool = False
    infer: bool = False
    source_session_id: SessionId | None = None


class MemoryStore:
    """Enforces secret scanning and prompt budgets on top of a MemoryBackendProtocol."""

    def __init__(
        self,
        backend: MemoryBackendProtocol,
        settings: MemorySettings,
    ) -> None:
        raise NotImplementedError

    @classmethod
    def from_mem0(cls, root_dir: Path, settings: MemorySettings) -> Self:
        """Construct a MemoryStore backed by embedded local Mem0 (`Mem0MemoryBackend`)."""
        raise NotImplementedError

    @property
    def backend(self) -> MemoryBackendProtocol:
        """Underlying open-source memory engine."""
        raise NotImplementedError

    async def initialize(self) -> None:
        """Initialize the underlying memory backend."""
        raise NotImplementedError

    async def render_core_sections(
        self,
        repository_id: str | None = None,
    ) -> dict[str, str]:
        """Render budget-capped pinned user and project memories as prompt sections."""
        raise NotImplementedError

    async def search(
        self,
        query: str,
        *,
        scope: MemoryScope | None = None,
        repository_id: str | None = None,
        session_id: SessionId | None = None,
        limit: int = 10,
    ) -> list[MemoryRecord]:
        """Run hybrid search across user, project, or session memories in Mem0."""
        raise NotImplementedError

    async def get(self, memory_id: MemoryId) -> MemoryRecord | None:
        """Fetch a single memory record by ID."""
        raise NotImplementedError

    async def list_memories(
        self,
        *,
        scope: MemoryScope | None = None,
        repository_id: str | None = None,
        session_id: SessionId | None = None,
        unconsolidated_only: bool = False,
        limit: int = 100,
    ) -> list[MemoryRecord]:
        """List stored memories with optional scope and Dream-consolidation filters."""
        raise NotImplementedError

    async def record(
        self,
        request: MemoryWriteRequest,
        *,
        repository_id: str | None = None,
    ) -> list[MemoryRecord]:
        """Scan for secrets and persist a memory write to the underlying backend."""
        raise NotImplementedError

    async def update(
        self,
        memory_id: MemoryId,
        fact: str,
        *,
        citations: Sequence[str] | None = None,
        pinned: bool | None = None,
        consolidated_by_dream: DreamId | None = None,
    ) -> MemoryRecord:
        """Secret-scan and update an existing memory record."""
        raise NotImplementedError

    async def delete(self, memory_id: MemoryId) -> bool:
        """Delete an obsolete or contradicted memory record."""
        raise NotImplementedError

    async def history(self, memory_id: MemoryId) -> list[MemoryHistoryEntry]:
        """Return ADD/UPDATE/DELETE history entries for a memory record."""
        raise NotImplementedError

    async def close(self) -> None:
        """Close the underlying memory backend."""
        raise NotImplementedError
