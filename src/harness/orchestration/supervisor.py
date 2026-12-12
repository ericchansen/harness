"""Layer 2 hierarchical subagent supervisor, live steering, and SQLite DAG /fleet runner."""

from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import Literal, Protocol, runtime_checkable

from pydantic import Field

from harness.orchestration.router import ModelRouter
from harness.orchestration.worktree import ChangesetProposal, WorktreeManager
from harness.plugins.hooks import HookBus
from harness.review.critic import AdversarialReviewer
from harness.sessions.manager import SessionManager
from harness.types import (
    AgentId,
    AgentRunStatus,
    CoordinatorToken,
    FrozenModel,
    IsolationMode,
    ReasoningEffort,
    SessionId,
    SteerMode,
    TokenUsage,
    UserInputRequestSpec,
)


class AgentVisibilityScope(StrEnum):
    """Tree visibility selector for list_agents and broadcast steering."""

    CHILDREN = "children"
    SIBLINGS = "siblings"
    ALL = "all"


class SubagentSpawnSpec(FrozenModel):
    """Typed parameters for spawning a sync or background subagent or remote peer."""

    parent_session_id: SessionId
    name: str
    description: str
    agent_type: str = "general"
    prompt: str
    execution_mode: Literal["sync", "background"] = "sync"
    isolation: IsolationMode = IsolationMode.SHARED
    model_id: str | None = None
    reasoning_effort: ReasoningEffort | None = None
    allowed_tools: tuple[str, ...] | None = None
    max_turns: int = Field(default=40, ge=1, le=500)


class SubagentTurnRecord(FrozenModel):
    """Single completed turn record captured inside a child subagent."""

    turn_index: int
    prompt: str
    response_markdown: str
    completed_at: datetime


class SubagentSnapshot(FrozenModel):
    """Point-in-time status, token usage, and pending input of a supervised subagent."""

    agent_id: AgentId
    parent_session_id: SessionId
    name: str
    agent_type: str
    status: AgentRunStatus
    isolation: IsolationMode
    worktree_path: Path | None = None
    changeset: ChangesetProposal | None = None
    awaiting_input: UserInputRequestSpec | None = None
    usage: TokenUsage = Field(default_factory=TokenUsage)
    turn_count: int = 0


class SubagentReadResult(FrozenModel):
    """Incremental history and status returned by AgentSupervisor.read."""

    snapshot: SubagentSnapshot
    turns: tuple[SubagentTurnRecord, ...] = ()
    final_output: str | None = None


class AgentTargetSelector(FrozenModel):
    """Recipient selector for write_agent (single ID, explicit list, or tree scope)."""

    agent_id: AgentId | None = None
    agent_ids: tuple[AgentId, ...] = ()
    scope: AgentVisibilityScope | None = None


class FleetTaskOutcome(FrozenModel):
    """Completion record for a single SQLite todo node executed by /fleet."""

    todo_id: str
    agent_id: AgentId
    succeeded: bool
    changeset: ChangesetProposal | None = None
    merged_commit_oid: str | None = None
    error: str | None = None


class FleetRunSummary(FrozenModel):
    """Summary of parallel DAG execution across ready SQLite todos."""

    session_id: SessionId
    outcomes: tuple[FleetTaskOutcome, ...]
    all_succeeded: bool


@runtime_checkable
class RemoteAgentBackendProtocol(Protocol):
    """Dependency-inverted protocol allowing Layer 3 A2A peers to mount as subagents."""

    @property
    def backend_prefix(self) -> str: ...

    async def start_remote(self, spec: SubagentSpawnSpec) -> SubagentSnapshot: ...

    async def send_remote(
        self,
        agent_id: AgentId,
        message: str,
        *,
        steer_mode: SteerMode = SteerMode.QUEUED,
    ) -> None: ...

    async def read_remote(
        self,
        agent_id: AgentId,
        *,
        since_turn: int = 0,
        wait: bool = False,
        timeout_s: float = 30.0,
    ) -> SubagentReadResult: ...

    async def cancel_remote(self, agent_id: AgentId) -> None: ...


class AgentSupervisor:
    """Supervises sync/background subagent trees, live steering, and /fleet DAG runs."""

    def __init__(
        self,
        sessions: SessionManager,
        router: ModelRouter,
        worktrees: WorktreeManager,
        reviewer: AdversarialReviewer,
        hooks: HookBus,
        *,
        max_concurrent: int = 8,
        max_depth: int = 3,
    ) -> None:
        raise NotImplementedError

    def register_remote_backend(self, backend: RemoteAgentBackendProtocol) -> None:
        """Mount a remote agent protocol adapter (e.g., 'a2a:') into spawn routing."""
        raise NotImplementedError

    async def spawn(self, spec: SubagentSpawnSpec) -> SubagentReadResult:
        """Launch a subagent synchronously (awaiting output) or in the background."""
        raise NotImplementedError

    async def read(
        self,
        agent_id: AgentId,
        *,
        since_turn: int = 0,
        wait: bool = False,
        timeout_s: float = 30.0,
    ) -> SubagentReadResult:
        """Read status and incremental turns from a running, idle, or completed agent."""
        raise NotImplementedError

    async def write(
        self,
        parent_session_id: SessionId,
        target: AgentTargetSelector,
        message: str,
        *,
        steer_mode: SteerMode = SteerMode.IMMEDIATE,
    ) -> tuple[AgentId, ...]:
        """Wake idle subagents or steer in-flight subagents via SteerMode.IMMEDIATE."""
        raise NotImplementedError

    async def stop(self, agent_id: AgentId) -> SubagentSnapshot:
        """Cancel a running subagent and terminate its child shells cleanly."""
        raise NotImplementedError

    def list_visible(
        self,
        session_id: SessionId,
        *,
        scope: AgentVisibilityScope = AgentVisibilityScope.CHILDREN,
        include_completed: bool = True,
    ) -> list[SubagentSnapshot]:
        """List supervised subagents within the caller's visibility scope."""
        raise NotImplementedError

    async def dispatch_ready_todos(
        self,
        session_id: SessionId,
        token: CoordinatorToken,
        repo_root: Path,
    ) -> FleetRunSummary:
        """Execute ready SQLite todo DAG nodes in parallel worktrees and gate merges."""
        raise NotImplementedError
