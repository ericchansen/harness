"""Layer 1 file-mutation guard: optimistic locking, plan-mode blocks, and worktree confinement."""

from enum import StrEnum
from pathlib import Path

from harness.config import PermissionRuleConfig
from harness.types import (
    AgentId,
    ExecutionMode,
    FileStamp,
    FrozenModel,
    GuardDecision,
    SessionId,
    StaleEditConflict,
)


class FileMutationKind(StrEnum):
    """Built-in file mutation operation intercepted by on_pre_tool_use."""

    EDIT = "edit"
    CREATE = "create"
    WRITE = "write"
    APPLY_PATCH = "apply_patch"
    DELETE = "delete"


class FileMutationContext(FrozenModel):
    """Input context evaluated before any workspace file write executes."""

    session_id: SessionId
    agent_id: AgentId | None = None
    mode: ExecutionMode
    kind: FileMutationKind
    target_path: Path
    workspace_root: Path
    session_artifact_dir: Path | None = None
    assigned_worktree: Path | None = None


class FileEditGuard:
    """Enforces read-before-write stamps, plan-mode boundaries, and worktree confinement."""

    def __init__(self, rules: tuple[PermissionRuleConfig, ...] = ()) -> None:
        raise NotImplementedError

    def compute_stamp(self, path: Path) -> FileStamp | None:
        """Compute current (mtime_ns, sha256, size_bytes) for an existing file on disk."""
        raise NotImplementedError

    def record_view(self, session_id: SessionId, stamp: FileStamp) -> None:
        """Record a read-time FileStamp when the view tool inspects a file."""
        raise NotImplementedError

    def last_viewed_stamp(self, session_id: SessionId, path: Path) -> FileStamp | None:
        """Return the most recent read-time FileStamp recorded for a session and path."""
        raise NotImplementedError

    async def check_mutation(
        self,
        ctx: FileMutationContext,
    ) -> GuardDecision | StaleEditConflict:
        """Validate mode, worktree bounds, secret rules, and concurrent external edits."""
        raise NotImplementedError

    def clear_session(self, session_id: SessionId) -> None:
        """Release per-session FileStamp ledger entries when a session closes."""
        raise NotImplementedError
