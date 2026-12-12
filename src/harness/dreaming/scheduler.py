"""Layer 2 PID lockfile, cooldown, and detached background auto-dream scheduler."""

from datetime import datetime
from pathlib import Path

from harness.config import DreamSettings
from harness.sessions.index import CrossSessionIndex
from harness.types import FrozenModel, MemoryScope


class DreamLockInfo(FrozenModel):
    """Metadata stored inside `.dream.lock` to prevent concurrent Dream processes."""

    pid: int
    acquired_at: datetime
    repository_id: str | None = None


class IdleTriggerDecision(FrozenModel):
    """Evaluation of whether session idle/exit should spawn an automatic Dream."""

    should_trigger: bool
    undreamed_count: int
    seconds_since_last_dream: float | None = None
    reason: str


class DreamScheduler:
    """Evaluates auto-dream thresholds on session idle and spawns detached workers."""

    def __init__(
        self,
        settings: DreamSettings,
        state_dir: Path,
        session_index: CrossSessionIndex,
    ) -> None:
        raise NotImplementedError

    def inspect_lock(self) -> DreamLockInfo | None:
        """Return active `.dream.lock` owner if its PID is still alive, else None."""
        raise NotImplementedError

    def acquire_lock(self, *, repository_id: str | None = None) -> DreamLockInfo | None:
        """Atomically acquire `.dream.lock` for the current process or return None."""
        raise NotImplementedError

    def release_lock(self) -> None:
        """Release `.dream.lock` if owned by the current process."""
        raise NotImplementedError

    async def evaluate_idle_trigger(
        self,
        *,
        repository_id: str | None = None,
    ) -> IdleTriggerDecision:
        """Check auto_enabled, min_undreamed_sessions, cooldown, and lock availability."""
        raise NotImplementedError

    async def spawn_detached_dream(
        self,
        *,
        scope: MemoryScope | None = None,
        repository_id: str | None = None,
        repo_root: Path | None = None,
    ) -> int | None:
        """Spawn a detached `harness dream --auto` background worker and return its PID."""
        raise NotImplementedError
