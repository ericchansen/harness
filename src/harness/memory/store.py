"""Layer 1 three-tier Markdown + SQLite FTS5 [[wiki-links]] memory store contracts."""

from collections.abc import Sequence
from datetime import datetime
from pathlib import Path

from pydantic import Field

from harness.config import MemorySettings
from harness.types import DreamId, FrozenModel, MemoryScope, SessionId


class SecretScanFailure(Exception):
    """Raised when a candidate memory write matches credential or secret patterns."""

    def __init__(self, rule_name: str, message: str) -> None:
        super().__init__(message)
        self.rule_name = rule_name


class CoreMemorySnapshot(FrozenModel):
    """Tier 0 pinned CORE.md content and byte-budget utilization."""

    scope: MemoryScope
    path: Path
    content: str
    byte_length: int
    max_bytes: int
    updated_at: datetime | None = None


class WikiFrontmatter(FrozenModel):
    """YAML frontmatter header on a Tier 1 pages/<slug>.md wiki document."""

    slug: str
    title: str
    scope: MemoryScope
    subject: str
    citations: tuple[str, ...] = ()
    links: tuple[str, ...] = ()
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    updated_at: datetime


class WikiPage(FrozenModel):
    """Full Tier 1 Markdown knowledge page with parsed metadata and [[wiki-links]]."""

    frontmatter: WikiFrontmatter
    body_markdown: str
    path: Path


class WikiNeighborSummary(FrozenModel):
    """One-hop [[wiki-link]] neighbor returned alongside primary FTS5 search hits."""

    slug: str
    title: str
    subject: str
    scope: MemoryScope
    summary_line: str


class WikiSearchHit(FrozenModel):
    """BM25 search result from memory_fts enriched with 1-hop linked neighbors."""

    slug: str
    title: str
    scope: MemoryScope
    subject: str
    bm25_score: float
    snippet: str
    citations: tuple[str, ...] = ()
    neighbors: tuple[WikiNeighborSummary, ...] = ()


class MemoryWriteRequest(FrozenModel):
    """Incremental fact or note submitted during a session or pre-compaction flush."""

    scope: MemoryScope
    subject: str
    fact_markdown: str
    citations: tuple[str, ...] = Field(min_length=1)
    source_session_id: SessionId | None = None
    target_slug: str | None = None


class MemoryInboxEntry(FrozenModel):
    """Tier 2 unconsolidated memory note awaiting verification by DreamRunner."""

    entry_id: int
    scope: MemoryScope
    subject: str
    fact_markdown: str
    citations: tuple[str, ...]
    source_session_id: SessionId | None = None
    created_at: datetime
    consolidated_by_dream: DreamId | None = None


class IndexRebuildStats(FrozenModel):
    """Counts produced when re-indexing Markdown wiki pages into SQLite FTS5."""

    scope: MemoryScope
    pages_indexed: int
    link_edges_indexed: int


class MemoryStore:
    """Manages user and project CORE.md, [[wiki-link]] pages, FTS5 index, and inbox."""

    def __init__(self, root_dir: Path, settings: MemorySettings) -> None:
        raise NotImplementedError

    async def initialize(self, repository_id: str | None = None) -> None:
        """Ensure user/project directories and SQLite FTS5 tables exist."""
        raise NotImplementedError

    async def render_core_sections(
        self,
        repository_id: str | None = None,
    ) -> dict[str, str]:
        """Render budget-capped user and project CORE.md system prompt sections."""
        raise NotImplementedError

    async def read_core(
        self,
        scope: MemoryScope,
        *,
        repository_id: str | None = None,
    ) -> CoreMemorySnapshot:
        """Read current CORE.md snapshot and byte utilization for the target scope."""
        raise NotImplementedError

    async def write_core(
        self,
        scope: MemoryScope,
        content: str,
        *,
        repository_id: str | None = None,
    ) -> CoreMemorySnapshot:
        """Atomically update CORE.md after validating byte budget and secret scan."""
        raise NotImplementedError

    async def search(
        self,
        query: str,
        *,
        scope: MemoryScope | None = None,
        repository_id: str | None = None,
        limit: int = 10,
    ) -> list[WikiSearchHit]:
        """Run BM25 FTS5 search and expand 1-hop [[wiki-link]] neighbor summaries."""
        raise NotImplementedError

    async def read_page(
        self,
        slug: str,
        *,
        scope: MemoryScope,
        repository_id: str | None = None,
    ) -> WikiPage | None:
        """Load a full Markdown wiki page by slug and scope."""
        raise NotImplementedError

    async def upsert_page(
        self,
        page: WikiPage,
        *,
        repository_id: str | None = None,
    ) -> WikiPage:
        """Write a Markdown wiki page and update its FTS5 row and [[wiki-link]] edges."""
        raise NotImplementedError

    async def delete_page(
        self,
        slug: str,
        *,
        scope: MemoryScope,
        repository_id: str | None = None,
    ) -> bool:
        """Delete an obsolete wiki page and remove its FTS5 and link-graph entries."""
        raise NotImplementedError

    async def record_note(
        self,
        request: MemoryWriteRequest,
        *,
        repository_id: str | None = None,
    ) -> MemoryInboxEntry:
        """Scan for secrets and append an incremental note to the unconsolidated inbox."""
        raise NotImplementedError

    async def list_unconsolidated_inbox(
        self,
        *,
        scope: MemoryScope | None = None,
        repository_id: str | None = None,
    ) -> list[MemoryInboxEntry]:
        """List inbox notes not yet consolidated by a Dream run."""
        raise NotImplementedError

    async def mark_inbox_consolidated(
        self,
        entry_ids: Sequence[int],
        dream_id: DreamId,
    ) -> int:
        """Mark inbox entries as folded into the wiki by a completed Dream run."""
        raise NotImplementedError

    async def rebuild_fts_and_links(
        self,
        scope: MemoryScope,
        *,
        repository_id: str | None = None,
    ) -> IndexRebuildStats:
        """Rebuild SQLite FTS5 rows and [[wiki-link]] edges from on-disk Markdown files."""
        raise NotImplementedError
