"""Layer 2 4-phase Dreaming memory consolidation and skill-synthesis contracts."""

from collections.abc import Sequence
from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import Literal

from harness.config import DreamSettings
from harness.memory.store import (
    CoreMemorySnapshot,
    MemoryInboxEntry,
    MemoryStore,
    WikiPage,
)
from harness.orchestration.router import ModelRouter
from harness.plugins.hooks import HookBus
from harness.review.critic import AdversarialReviewer, CouncilVerdict
from harness.sdkadapter import CopilotRuntimeProtocol
from harness.sessions.index import CrossSessionIndex, SessionSummaryRow
from harness.types import DreamId, FrozenModel, MemoryScope, SessionId


class DreamPhase(StrEnum):
    """Four deterministic stages of a DreamRunner execution."""

    GATHER = "gather"
    VERIFY_CITATIONS = "verify_citations"
    SYNTHESIZE_AND_CRITIQUE = "synthesize_and_critique"
    SNAPSHOT_AND_APPLY = "snapshot_and_apply"


class CitationStatus(StrEnum):
    """Live codebase verification status of a file/line/symbol memory citation."""

    VERIFIED = "verified"
    STALE = "stale"
    MISSING = "missing"
    EXTERNAL = "external"


class CitationCheck(FrozenModel):
    """Verification outcome for a single citation checked via view/grep/lsp."""

    citation: str
    status: CitationStatus
    evidence_summary: str
    replacement_citation: str | None = None


class SkillSynthesisCandidate(FrozenModel):
    """Reusable SKILL.md or plugin drafted from repeated multi-session workflows."""

    slug: str
    description: str
    proposed_skill_markdown: str
    supporting_sessions: tuple[SessionId, ...]


class DreamRequest(FrozenModel):
    """Parameters initiating a manual or idle-triggered Dream consolidation run."""

    scope: MemoryScope | None = None
    repository_id: str | None = None
    repo_root: Path | None = None
    steering_instructions: str | None = None
    dry_run: bool = False
    trigger: Literal["manual", "auto_idle"] = "manual"


class DreamInputBundle(FrozenModel):
    """Phase 1 gathered inputs across existing memory, inbox, and session logs."""

    dream_id: DreamId
    request: DreamRequest
    undreamed_sessions: tuple[SessionSummaryRow, ...]
    inbox_entries: tuple[MemoryInboxEntry, ...]
    existing_cores: tuple[CoreMemorySnapshot, ...]
    existing_wiki_slugs: tuple[str, ...]


class DreamSynthesisPlan(FrozenModel):
    """Phase 3 proposed memory updates prior to snapshot commit."""

    dream_id: DreamId
    pages_to_upsert: tuple[WikiPage, ...] = ()
    slugs_to_prune: tuple[tuple[MemoryScope, str], ...] = ()
    updated_user_core: str | None = None
    updated_project_core: str | None = None
    skill_candidates: tuple[SkillSynthesisCandidate, ...] = ()
    critic_verdict: CouncilVerdict | None = None
    changelog_markdown: str


class DreamSnapshot(FrozenModel):
    """Reversible pre-dream backup metadata enabling `harness dream --undo`."""

    dream_id: DreamId
    snapshot_dir: Path
    created_at: datetime
    sessions_marked: tuple[SessionId, ...]
    inbox_ids_marked: tuple[int, ...]


class DreamReport(FrozenModel):
    """Final report returned when a Dream consolidation run finishes."""

    dream_id: DreamId
    dry_run: bool
    sessions_consolidated: int
    inbox_entries_consolidated: int
    pages_upserted: int
    pages_pruned: int
    stale_citations_fixed_or_pruned: int
    staged_skills: tuple[SkillSynthesisCandidate, ...] = ()
    snapshot: DreamSnapshot | None = None
    changelog_markdown: str


class DreamRollbackReport(FrozenModel):
    """Result of restoring pre-dream CORE.md, wiki pages, and undreamed flags."""

    dream_id: DreamId
    restored_files: tuple[Path, ...]
    sessions_unmarked: int


class DreamRunner:
    """Mines transcripts, verifies citations against code, updates wiki/CORE.md, and snapshots."""

    def __init__(
        self,
        settings: DreamSettings,
        runtime: CopilotRuntimeProtocol,
        router: ModelRouter,
        memory: MemoryStore,
        session_index: CrossSessionIndex,
        reviewer: AdversarialReviewer,
        hooks: HookBus,
    ) -> None:
        raise NotImplementedError

    async def gather(self, request: DreamRequest) -> DreamInputBundle:
        """Phase 1: Load undreamed sessions, unconsolidated inbox items, and wiki state."""
        raise NotImplementedError

    async def verify_citations(
        self,
        bundle: DreamInputBundle,
    ) -> list[CitationCheck]:
        """Phase 2: Verify file/line/symbol citations against repo_root via read-only tools."""
        raise NotImplementedError

    async def synthesize_and_critique(
        self,
        bundle: DreamInputBundle,
        citation_checks: Sequence[CitationCheck],
    ) -> DreamSynthesisPlan:
        """Phase 3: Deduplicate, resolve contradictions, promote CORE.md, and run critic gate."""
        raise NotImplementedError

    async def apply_with_snapshot(
        self,
        bundle: DreamInputBundle,
        plan: DreamSynthesisPlan,
    ) -> DreamReport:
        """Phase 4: Save rollback snapshot, write wiki/CORE.md, and stamp dreamed_at."""
        raise NotImplementedError

    async def run(self, request: DreamRequest) -> DreamReport:
        """Execute all four Dreaming phases end to end."""
        raise NotImplementedError

    async def undo(self, dream_id: DreamId | None = None) -> DreamRollbackReport:
        """Roll back the specified (or latest) Dream snapshot and restore dreamed_at NULL."""
        raise NotImplementedError

    async def list_snapshots(self, *, limit: int = 20) -> list[DreamSnapshot]:
        """List historical Dream snapshots available for inspection or rollback."""
        raise NotImplementedError
