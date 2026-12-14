"""Layer 1 typed schemas and adapter shells for agent-facing memory tools."""

from pydantic import Field

from harness.memory.store import (
    MemoryInboxEntry,
    MemoryStore,
    WikiPage,
    WikiSearchHit,
)
from harness.types import FrozenModel, MemoryScope, SessionId


class MemorySearchArgs(FrozenModel):
    """Input schema for the memory_search custom agent tool."""

    query: str
    scope: MemoryScope | None = None
    limit: int = Field(default=8, ge=1, le=25)


class MemorySearchOutput(FrozenModel):
    """Structured output returned by memory_search."""

    hits: tuple[WikiSearchHit, ...]


class MemoryReadArgs(FrozenModel):
    """Input schema for the memory_read custom agent tool."""

    slug: str
    scope: MemoryScope = MemoryScope.PROJECT


class MemoryReadOutput(FrozenModel):
    """Structured output returned by memory_read."""

    found: bool
    page: WikiPage | None = None


class MemoryWriteArgs(FrozenModel):
    """Input schema for the secret-guarded memory_write custom agent tool."""

    scope: MemoryScope
    subject: str
    fact_markdown: str
    citations: tuple[str, ...] = Field(min_length=1)
    target_slug: str | None = None


class MemoryWriteOutput(FrozenModel):
    """Structured output returned by memory_write."""

    entry: MemoryInboxEntry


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
        """Execute FTS5 + [[wiki-link]] search across user and project memory."""
        raise NotImplementedError

    async def read(self, args: MemoryReadArgs) -> MemoryReadOutput:
        """Read a full Markdown wiki page by slug."""
        raise NotImplementedError

    async def write(self, args: MemoryWriteArgs) -> MemoryWriteOutput:
        """Validate and persist a new incremental memory note into the inbox."""
        raise NotImplementedError
