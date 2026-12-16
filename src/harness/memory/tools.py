"""Layer 1 typed schemas and adapter shells for agent-facing Mem0 memory tools."""

from pydantic import Field

from harness.memory.backends import MemoryHistoryEntry, MemoryRecord
from harness.memory.store import MemoryStore
from harness.types import FrozenModel, MemoryId, MemoryScope, SessionId


class MemorySearchArgs(FrozenModel):
    """Input schema for the memory_search custom agent tool."""

    query: str
    scope: MemoryScope | None = None
    limit: int = Field(default=8, ge=1, le=25)


class MemorySearchOutput(FrozenModel):
    """Structured output returned by memory_search."""

    hits: tuple[MemoryRecord, ...]


class MemoryReadArgs(FrozenModel):
    """Input schema for the memory_read custom agent tool."""

    memory_id: MemoryId
    include_history: bool = False


class MemoryReadOutput(FrozenModel):
    """Structured output returned by memory_read."""

    found: bool
    record: MemoryRecord | None = None
    history: tuple[MemoryHistoryEntry, ...] = ()


class MemoryWriteArgs(FrozenModel):
    """Input schema for the secret-guarded memory_write custom agent tool."""

    scope: MemoryScope
    subject: str
    fact: str
    citations: tuple[str, ...] = Field(min_length=1)
    pinned: bool = False


class MemoryWriteOutput(FrozenModel):
    """Structured output returned by memory_write."""

    records: tuple[MemoryRecord, ...]


class MemoryToolset:
    """Binds memory_search, memory_read, and memory_write to a session context."""

    def __init__(
        self,
        store: MemoryStore,
        *,
        session_id: SessionId,
        repository_id: str | None = None,
    ) -> None:
        raise NotImplementedError

    async def search(self, args: MemorySearchArgs) -> MemorySearchOutput:
        """Execute hybrid Mem0 search across user, project, and session memory."""
        raise NotImplementedError

    async def read(self, args: MemoryReadArgs) -> MemoryReadOutput:
        """Fetch a Mem0 memory item and optional mutation history by ID."""
        raise NotImplementedError

    async def write(self, args: MemoryWriteArgs) -> MemoryWriteOutput:
        """Secret-scan and persist a new memory fact into Mem0."""
        raise NotImplementedError
