"""Layer 3 inbound Starlette/Uvicorn A2A server exposing harness sessions and skills."""

from collections.abc import AsyncIterator
from typing import TYPE_CHECKING

from harness.a2a.client import A2ATaskSnapshot, RemoteAgentCard
from harness.config import A2ASettings
from harness.plugins.manager import PluginManager
from harness.sessions.manager import SessionManager

if TYPE_CHECKING:
    from starlette.applications import Starlette


class A2AHostServer:
    """Publishes `/.well-known/agent-card.json` and serves inbound A2A tasks."""

    def __init__(
        self,
        settings: A2ASettings,
        sessions: SessionManager,
        plugins: PluginManager,
        *,
        public_base_url: str,
    ) -> None:
        raise NotImplementedError

    def build_agent_card(self) -> RemoteAgentCard:
        """Generate AgentCard advertising loaded SKILL.md skills and .agent.md personas."""
        raise NotImplementedError

    async def handle_send(
        self,
        prompt: str,
        *,
        context_id: str | None = None,
        task_id: str | None = None,
    ) -> A2ATaskSnapshot:
        """Map contextId to a managed session and execute a single A2A request."""
        raise NotImplementedError

    def handle_stream(
        self,
        prompt: str,
        *,
        context_id: str | None = None,
        task_id: str | None = None,
    ) -> AsyncIterator[A2ATaskSnapshot]:
        """Stream TaskStatusUpdateEvent and TaskArtifactUpdateEvent frames over SSE."""
        raise NotImplementedError

    async def handle_get_task(self, task_id: str) -> A2ATaskSnapshot:
        """Return current task snapshot or raise TaskNotFoundError."""
        raise NotImplementedError

    async def handle_cancel_task(self, task_id: str) -> A2ATaskSnapshot:
        """Abort the underlying session turn bound to task_id."""
        raise NotImplementedError

    def build_asgi_app(self) -> "Starlette":
        """Construct the Starlette ASGI app mounting AgentCard and JSON-RPC/SSE routes."""
        raise NotImplementedError
