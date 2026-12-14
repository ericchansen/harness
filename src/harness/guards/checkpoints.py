"""Layer 1 off-index git plumbing checkpoints for /undo, /rewind, and /fork."""

from datetime import datetime
from pathlib import Path

from harness.types import (
    CheckpointId,
    FrozenModel,
    SessionId,
    TurnId,
)


class CheckpointMeta(FrozenModel):
    """Metadata for a shadow GIT_INDEX_FILE workspace tree snapshot."""

    checkpoint_id: CheckpointId
    session_id: SessionId
    turn_id: TurnId
    git_tree_oid: str
    head_commit_oid: str
    created_at: datetime
    label: str | None = None


class RewindResult(FrozenModel):
    """Summary of files restored when rewinding a workspace to a prior checkpoint."""

    checkpoint_id: CheckpointId
    restored_files: tuple[Path, ...]
    removed_untracked_files: tuple[Path, ...]


class WorktreeForkResult(FrozenModel):
    """Details of a forked git worktree materialized from a session checkpoint."""

    source_session_id: SessionId
    source_checkpoint_id: CheckpointId | None
    worktree_path: Path
    branch_name: str


class ShadowCheckpointStore:
    """Captures and restores workspace state via shadow git indices without touching .git/index."""

    def __init__(self, storage_root: Path) -> None:
        raise NotImplementedError

    async def snapshot_before_turn(
        self,
        session_id: SessionId,
        turn_id: TurnId,
        repo_root: Path,
        *,
        label: str | None = None,
    ) -> CheckpointMeta:
        """Write a git tree object from a shadow index before a mutating turn starts."""
        raise NotImplementedError

    async def list_checkpoints(self, session_id: SessionId) -> list[CheckpointMeta]:
        """Return ordered checkpoints recorded for the given session."""
        raise NotImplementedError

    async def diff_since(self, checkpoint_id: CheckpointId, repo_root: Path) -> str:
        """Render a unified git diff between the checkpoint tree and current working tree."""
        raise NotImplementedError

    async def rewind(self, checkpoint_id: CheckpointId, repo_root: Path) -> RewindResult:
        """Restore working-tree files to match the recorded git tree snapshot."""
        raise NotImplementedError

    async def fork_to_worktree(
        self,
        session_id: SessionId,
        repo_root: Path,
        *,
        branch_slug: str,
        at_checkpoint: CheckpointId | None = None,
    ) -> WorktreeForkResult:
        """Create an isolated git worktree checked out at the checkpoint state."""
        raise NotImplementedError
