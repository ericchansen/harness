"""Layer 1 open-source agent memory backend protocol and Mem0 (`mem0ai`) adapter."""

from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Literal, Protocol, runtime_checkable

from pydantic import Field

from harness.config import MemorySettings
from harness.types import (
    DreamId,
    FrozenModel,
    JsonObject,
    MemoryId,
    MemoryScope,
    SessionId,
)

if TYPE_CHECKING:
    from mem0 import AsyncMemory


class MemoryRecord(FrozenModel):
    """Normalized agent memory item persisted in Mem0."""

    memory_id: MemoryId
    memory: str
    scope: MemoryScope
    subject: str | None = None
    citations: tuple[str, ...] = ()
    pinned: bool = False
    score: float | None = None
    source_session_id: SessionId | None = None
    consolidated_by_dream: DreamId | None = None
    metadata: JsonObject = Field(default_factory=dict)
    created_at: datetime | None = None
    updated_at: datetime | None = None


class MemoryHistoryEntry(FrozenModel):
    """Audit ledger entry recorded in Mem0's local SQLite history database."""

    memory_id: MemoryId
    event: Literal["ADD", "UPDATE", "DELETE"]
    old_memory: str | None = None
    new_memory: str | None = None
    created_at: datetime | None = None


@runtime_checkable
class MemoryBackendProtocol(Protocol):
    """Pluggable async storage contract for open-source agent memory engines."""

    async def initialize(self) -> None:
        """Initialize local vector, entity, and history stores."""
        ...

    async def add(
        self,
        content: str | Sequence[dict[str, str]],
        *,
        scope: MemoryScope,
        repository_id: str | None = None,
        session_id: SessionId | None = None,
        metadata: JsonObject | None = None,
        infer: bool = False,
    ) -> list[MemoryRecord]:
        """Store or extract memories scoped to user_id, agent_id (project), or run_id."""
        ...

    async def search(
        self,
        query: str,
        *,
        scope: MemoryScope | None = None,
        repository_id: str | None = None,
        session_id: SessionId | None = None,
        metadata_filters: JsonObject | None = None,
        limit: int = 10,
    ) -> list[MemoryRecord]:
        """Run hybrid vector + BM25 + entity search across scoped memories."""
        ...

    async def get(self, memory_id: MemoryId) -> MemoryRecord | None:
        """Fetch a single memory item by ID."""
        ...

    async def list_memories(
        self,
        *,
        scope: MemoryScope | None = None,
        repository_id: str | None = None,
        session_id: SessionId | None = None,
        metadata_filters: JsonObject | None = None,
        limit: int = 100,
    ) -> list[MemoryRecord]:
        """List stored memories matching the scope and metadata filters."""
        ...

    async def update(
        self,
        memory_id: MemoryId,
        text: str,
        *,
        metadata: JsonObject | None = None,
    ) -> MemoryRecord:
        """Update an existing memory's text and metadata."""
        ...

    async def delete(self, memory_id: MemoryId) -> bool:
        """Delete a memory item by ID."""
        ...

    async def history(self, memory_id: MemoryId) -> list[MemoryHistoryEntry]:
        """Return ADD/UPDATE/DELETE mutation history for a memory item."""
        ...

    async def close(self) -> None:
        """Release underlying local database and vector store resources."""
        ...


class Mem0MemoryBackend:
    """Embedded open-source Mem0 (`mem0ai` AsyncMemory) backend (local Qdrant + SQLite)."""

    def __init__(
        self,
        storage_dir: Path,
        settings: MemorySettings,
        *,
        client: "AsyncMemory | None" = None,
    ) -> None:
        raise NotImplementedError

    async def initialize(self) -> None:
        """Set MEM0_TELEMETRY=false if configured and initialize AsyncMemory."""
        raise NotImplementedError

    async def add(
        self,
        content: str | Sequence[dict[str, str]],
        *,
        scope: MemoryScope,
        repository_id: str | None = None,
        session_id: SessionId | None = None,
        metadata: JsonObject | None = None,
        infer: bool = False,
    ) -> list[MemoryRecord]:
        """Persist or extract scoped memories via Mem0 AsyncMemory.add."""
        raise NotImplementedError

    async def search(
        self,
        query: str,
        *,
        scope: MemoryScope | None = None,
        repository_id: str | None = None,
        session_id: SessionId | None = None,
        metadata_filters: JsonObject | None = None,
        limit: int = 10,
    ) -> list[MemoryRecord]:
        """Search memories via Mem0 AsyncMemory.search hybrid retrieval."""
        raise NotImplementedError

    async def get(self, memory_id: MemoryId) -> MemoryRecord | None:
        """Load a single memory item via Mem0 AsyncMemory.get."""
        raise NotImplementedError

    async def list_memories(
        self,
        *,
        scope: MemoryScope | None = None,
        repository_id: str | None = None,
        session_id: SessionId | None = None,
        metadata_filters: JsonObject | None = None,
        limit: int = 100,
    ) -> list[MemoryRecord]:
        """List scoped memories via Mem0 AsyncMemory.get_all."""
        raise NotImplementedError

    async def update(
        self,
        memory_id: MemoryId,
        text: str,
        *,
        metadata: JsonObject | None = None,
    ) -> MemoryRecord:
        """Update memory text and metadata via Mem0 AsyncMemory.update."""
        raise NotImplementedError

    async def delete(self, memory_id: MemoryId) -> bool:
        """Delete a memory item via Mem0 AsyncMemory.delete."""
        raise NotImplementedError

    async def history(self, memory_id: MemoryId) -> list[MemoryHistoryEntry]:
        """Fetch SQLite mutation history via Mem0 AsyncMemory.history."""
        raise NotImplementedError

    async def close(self) -> None:
        """Close local Qdrant and SQLite handles held by AsyncMemory."""
        raise NotImplementedError
