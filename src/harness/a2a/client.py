"""Layer 3 outbound Agent2Agent (A2A) client and AgentSupervisor peer bridge."""

from collections.abc import AsyncIterator
from datetime import datetime
from enum import StrEnum

from harness.config import A2APeerEndpoint
from harness.orchestration.supervisor import (
    RemoteAgentBackendProtocol,
    SubagentReadResult,
    SubagentSnapshot,
    SubagentSpawnSpec,
)
from harness.types import AgentId, ContentPart, FrozenModel, SteerMode


class A2ATaskState(StrEnum):
    """Canonical task states from the A2A Protocol specification."""

    SUBMITTED = "TASK_STATE_SUBMITTED"
    WORKING = "TASK_STATE_WORKING"
    INPUT_REQUIRED = "TASK_STATE_INPUT_REQUIRED"
    COMPLETED = "TASK_STATE_COMPLETED"
    FAILED = "TASK_STATE_FAILED"
    CANCELED = "TASK_STATE_CANCELED"
    REJECTED = "TASK_STATE_REJECTED"


class RemoteAgentSkill(FrozenModel):
    """Skill capability advertised inside a peer's `/.well-known/agent-card.json`."""

    skill_id: str
    name: str
    description: str
    tags: tuple[str, ...] = ()


class RemoteAgentCard(FrozenModel):
    """Parsed metadata from a remote A2A server's AgentCard document."""

    peer_name: str
    endpoint_url: str
    version: str
    description: str
    supports_streaming: bool = True
    supports_push_notifications: bool = False
    skills: tuple[RemoteAgentSkill, ...] = ()


class A2ATaskArtifact(FrozenModel):
    """Artifact emitted via A2A TaskArtifactUpdateEvent."""

    artifact_id: str
    name: str
    parts: tuple[ContentPart, ...]


class A2ATaskSnapshot(FrozenModel):
    """Normalized state of an in-flight or terminal remote A2A task."""

    peer_name: str
    context_id: str
    task_id: str
    state: A2ATaskState
    latest_message: str | None = None
    artifacts: tuple[A2ATaskArtifact, ...] = ()
    updated_at: datetime


class A2AClientBridge(RemoteAgentBackendProtocol):
    """Discovers remote A2A peers and mounts `a2a:<peer>` into AgentSupervisor."""

    def __init__(self, peers: tuple[A2APeerEndpoint, ...] = ()) -> None:
        raise NotImplementedError

    @property
    def backend_prefix(self) -> str:
        """Return `'a2a:'` routing prefix for AgentSupervisor."""
        raise NotImplementedError

    async def discover_card(self, peer_name: str) -> RemoteAgentCard:
        """Fetch and validate `/.well-known/agent-card.json` for a configured peer."""
        raise NotImplementedError

    async def send_message(
        self,
        peer_name: str,
        prompt: str,
        *,
        context_id: str | None = None,
        task_id: str | None = None,
    ) -> A2ATaskSnapshot:
        """Send a synchronous A2A `message/send` request."""
        raise NotImplementedError

    def stream_message(
        self,
        peer_name: str,
        prompt: str,
        *,
        context_id: str | None = None,
        task_id: str | None = None,
    ) -> AsyncIterator[A2ATaskSnapshot]:
        """Open an A2A SSE `message/stream` lifecycle subscription."""
        raise NotImplementedError

    async def get_task(self, peer_name: str, task_id: str) -> A2ATaskSnapshot:
        """Poll current remote task state via A2A `tasks/get`."""
        raise NotImplementedError

    async def cancel_task(self, peer_name: str, task_id: str) -> A2ATaskSnapshot:
        """Request remote task cancellation via A2A `tasks/cancel`."""
        raise NotImplementedError

    async def start_remote(self, spec: SubagentSpawnSpec) -> SubagentSnapshot:
        """Start a remote A2A task backing an AgentSupervisor subagent handle."""
        raise NotImplementedError

    async def send_remote(
        self,
        agent_id: AgentId,
        message: str,
        *,
        steer_mode: SteerMode = SteerMode.QUEUED,
    ) -> None:
        """Deliver a follow-up or INPUT_REQUIRED response on the bound contextId/taskId."""
        raise NotImplementedError

    async def read_remote(
        self,
        agent_id: AgentId,
        *,
        since_turn: int = 0,
        wait: bool = False,
        timeout_s: float = 30.0,
    ) -> SubagentReadResult:
        """Read remote A2A task status and incremental messages."""
        raise NotImplementedError

    async def cancel_remote(self, agent_id: AgentId) -> None:
        """Cancel the remote A2A task bound to agent_id."""
        raise NotImplementedError
