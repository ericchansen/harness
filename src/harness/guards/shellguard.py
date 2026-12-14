"""Layer 1 shell execution guard: command policy, plan-mode allowlist, and env injection."""

from collections.abc import Mapping
from enum import StrEnum
from pathlib import Path

from harness.config import PermissionRuleConfig
from harness.types import (
    AgentId,
    ExecutionMode,
    FrozenModel,
    GuardDecision,
    SessionId,
)


class ShellRunMode(StrEnum):
    """Execution lifecycle mode requested on the native shell tool."""

    SYNC = "sync"
    ASYNC = "async"
    DETACHED = "detached"


class ShellCommandContext(FrozenModel):
    """Input context evaluated before spawning a PowerShell or Bash command."""

    session_id: SessionId
    agent_id: AgentId | None = None
    is_sibling_worker: bool = False
    mode: ExecutionMode
    run_mode: ShellRunMode = ShellRunMode.SYNC
    command: str
    cwd: Path
    workspace_root: Path
    assigned_worktree: Path | None = None


class ShellExecutionGuard:
    """Validates shell commands against safety invariants and builds isolated environments."""

    def __init__(self, rules: tuple[PermissionRuleConfig, ...] = ()) -> None:
        raise NotImplementedError

    async def resolve_env(
        self,
        session_id: SessionId,
        cwd: Path,
        base_env: Mapping[str, str],
        *,
        worktree_port_offset: int = 0,
    ) -> dict[str, str]:
        """Construct the child shell environment while scrubbing internal auth secrets."""
        raise NotImplementedError

    async def check_command(self, ctx: ShellCommandContext) -> GuardDecision:
        """Block force-pushes to default branches, rogue sibling git ops, and plan-mode writes."""
        raise NotImplementedError
