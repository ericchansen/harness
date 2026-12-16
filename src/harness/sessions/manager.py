"""Layer 1 session lifecycle, mode transitions, plan gates, and compaction hooks."""

from datetime import datetime
from pathlib import Path
from typing import Literal

from pydantic import Field

from harness.memory.store import MemoryStore
from harness.sdkadapter import (
    CompactionSummary,
    CopilotRuntimeProtocol,
    CopilotSessionProtocol,
    SdkCustomizationPaths,
    SdkMcpServerMount,
)
from harness.sessions.index import CrossSessionIndex
from harness.types import (
    ExecutionMode,
    FrozenModel,
    ReasoningEffort,
    SessionId,
    SteerMode,
    SystemNotification,
    TurnId,
)


class CreateSessionRequest(FrozenModel):
    """High-level parameters for creating a managed Harness session."""

    name: str | None = None
    working_directory: Path
    model_id: str = "auto"
    reasoning_effort: ReasoningEffort | None = None
    mode: ExecutionMode = ExecutionMode.INTERACTIVE
    repository_id: str | None = None
    customizations: SdkCustomizationPaths = Field(default_factory=SdkCustomizationPaths)
    mcp_servers: tuple[SdkMcpServerMount, ...] = ()
    available_tools: tuple[str, ...] | None = None
    excluded_tools: tuple[str, ...] = ()


class SessionOverrides(FrozenModel):
    """Optional runtime overrides when warm-resuming an existing session."""

    model_id: str | None = None
    reasoning_effort: ReasoningEffort | None = None
    mode: ExecutionMode | None = None


class ManagedSession(FrozenModel):
    """Immutable descriptor of a live session tracked by SessionManager."""

    session_id: SessionId
    name: str | None = None
    working_directory: Path
    workspace_state_path: Path | None = None
    repository_id: str | None = None
    mode: ExecutionMode
    model_id: str
    created_at: datetime


class ModeTransitionResult(FrozenModel):
    """Result of switching between plan, interactive, and autopilot modes."""

    session_id: SessionId
    previous_mode: ExecutionMode
    current_mode: ExecutionMode


class ExitPlanProposal(FrozenModel):
    """Plan approval submission issued when exiting plan mode."""

    summary: str
    recommended_action: Literal["autopilot", "interactive", "exit_only"] = "autopilot"
    require_rubber_duck_pass: bool = False


class PlanApprovalDecision(FrozenModel):
    """User or parent-coordinator decision on an ExitPlanProposal."""

    approved: bool
    target_mode: ExecutionMode | None = None
    feedback: str | None = None


class CompactionStartEvent(FrozenModel):
    """Payload received when SDK background infinite-session compaction starts."""

    session_id: SessionId
    compaction_attempt_id: str
    pre_compaction_tokens: int
    model_id: str | None = None


class PreCompactionFlushReceipt(FrozenModel):
    """Audit receipt from flushing durable session facts before history shrinks."""

    session_id: SessionId
    compaction_attempt_id: str
    notes_flushed: int


class IndexedCheckpointReceipt(FrozenModel):
    """Audit receipt from indexing an SDK compaction summary into CrossSessionIndex."""

    session_id: SessionId
    checkpoint_number: int | None
    indexed_at: datetime


class SessionManager:
    """Coordinates CopilotSession lifecycles, modes, plans, steering, and compaction."""

    def __init__(
        self,
        runtime: CopilotRuntimeProtocol,
        index: CrossSessionIndex,
        memory: MemoryStore,
    ) -> None:
        raise NotImplementedError

    async def create(self, request: CreateSessionRequest) -> ManagedSession:
        """Create a new SDK session with pinned Mem0 sections and infinite-session watermarks."""
        raise NotImplementedError

    async def resume(
        self,
        session_id: SessionId,
        *,
        overrides: SessionOverrides | None = None,
    ) -> ManagedSession:
        """Warm-resume a persisted session and refresh pinned system prompt sections."""
        raise NotImplementedError

    def get_handle(self, session_id: SessionId) -> CopilotSessionProtocol:
        """Return the active CopilotSessionProtocol handle or raise KeyError."""
        raise NotImplementedError

    def list_active(self) -> list[ManagedSession]:
        """List currently open sessions attached to this host."""
        raise NotImplementedError

    async def set_mode(
        self,
        session_id: SessionId,
        mode: ExecutionMode,
    ) -> ModeTransitionResult:
        """Switch session operating mode via session.rpc.mode.set and update guards."""
        raise NotImplementedError

    async def read_plan(self, session_id: SessionId) -> str | None:
        """Read the current plan.md artifact from the session workspace."""
        raise NotImplementedError

    async def update_plan(self, session_id: SessionId, content: str) -> None:
        """Write updated plan.md content to the session workspace."""
        raise NotImplementedError

    async def exit_plan_mode(
        self,
        session_id: SessionId,
        proposal: ExitPlanProposal,
    ) -> PlanApprovalDecision:
        """Validate acyclic todos DAG, request approval, and transition session mode."""
        raise NotImplementedError

    async def steer(
        self,
        session_id: SessionId,
        message: str,
        *,
        mode: SteerMode = SteerMode.IMMEDIATE,
    ) -> TurnId:
        """Send a queued turn or inject immediate mid-turn steering without aborting."""
        raise NotImplementedError

    async def push_notification(
        self,
        session_id: SessionId,
        notification: SystemNotification,
    ) -> None:
        """Deliver an asynchronous subagent, shell, or protocol completion notification."""
        raise NotImplementedError

    async def compact_now(self, session_id: SessionId) -> CompactionSummary:
        """Trigger an explicit manual compaction pass on the session."""
        raise NotImplementedError

    async def handle_compaction_start(
        self,
        event: CompactionStartEvent,
    ) -> PreCompactionFlushReceipt:
        """Flush durable facts from pre-compaction turns into Mem0 via MemoryStore."""
        raise NotImplementedError

    async def handle_compaction_complete(
        self,
        session_id: SessionId,
        summary: CompactionSummary,
    ) -> IndexedCheckpointReceipt:
        """Persist completed compaction summary metadata into CrossSessionIndex."""
        raise NotImplementedError

    async def close(self, session_id: SessionId) -> None:
        """Disconnect an active session and trigger incremental transcript indexing."""
        raise NotImplementedError
