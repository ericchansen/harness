"""Layer 2 isolated git worktrees and CoordinatorToken-gated changeset merges."""

from datetime import datetime
from enum import StrEnum
from pathlib import Path

from harness.review.critic import CouncilVerdict
from harness.types import (
    AgentId,
    ChangesetId,
    CoordinatorToken,
    FrozenModel,
    SessionId,
)


class ChangesetStatus(StrEnum):
    """Lifecycle status of an isolated subagent worktree changeset."""

    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    MERGED = "merged"
    REJECTED = "rejected"
    CONFLICTED = "conflicted"


class IsolatedWorktree(FrozenModel):
    """Filesystem and git branch binding for a worktree-isolated subagent."""

    agent_id: AgentId
    parent_session_id: SessionId
    repo_root: Path
    worktree_path: Path
    branch_name: str
    base_commit_oid: str
    port_offset: int = 0


class ChangesetProposal(FrozenModel):
    """Immutable diff and commit bundle emitted by a worker subagent upon completion."""

    changeset_id: ChangesetId
    agent_id: AgentId
    parent_session_id: SessionId
    branch_name: str
    base_commit_oid: str
    head_commit_oid: str
    changed_files: tuple[Path, ...]
    diff_stat: str
    status: ChangesetStatus = ChangesetStatus.PENDING_REVIEW
    created_at: datetime


class MergeOutcome(FrozenModel):
    """Result of integrating a verified worker ChangesetProposal into parent branch."""

    changeset_id: ChangesetId
    merged: bool
    resulting_commit_oid: str | None = None
    conflict_files: tuple[Path, ...] = ()
    summary: str


class WorktreeManager:
    """Manages isolated worker checkouts and enforces coordinator-only merge authority."""

    def __init__(self, worktrees_root: Path) -> None:
        raise NotImplementedError

    async def provision(
        self,
        parent_session_id: SessionId,
        agent_id: AgentId,
        repo_root: Path,
        *,
        base_ref: str = "HEAD",
    ) -> IsolatedWorktree:
        """Create an isolated git worktree and branch for a mutating worker subagent."""
        raise NotImplementedError

    async def capture_changeset(self, worktree: IsolatedWorktree) -> ChangesetProposal:
        """Inspect worker commits/diffs and register an immutable ChangesetProposal."""
        raise NotImplementedError

    def get_changeset(self, changeset_id: ChangesetId) -> ChangesetProposal:
        """Look up a registered ChangesetProposal by ID."""
        raise NotImplementedError

    async def merge_changeset(
        self,
        token: CoordinatorToken,
        changeset_id: ChangesetId,
        *,
        target_worktree: Path,
        checks_passed: bool = True,
        review_verdict: CouncilVerdict | None = None,
    ) -> MergeOutcome:
        """Rebase/merge a worker changeset; requires unforgeable CoordinatorToken."""
        raise NotImplementedError

    async def cleanup(self, worktree: IsolatedWorktree, *, force: bool = False) -> None:
        """Remove a temporary worker worktree checkout after merge or cancellation."""
        raise NotImplementedError
