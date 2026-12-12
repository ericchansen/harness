"""Layer 3 WebSocket Agent Host Protocol server syncing VS Code and custom UIs."""

from datetime import datetime
from pathlib import Path

from harness.ahp.protocol import (
    AhpCommandEnvelope,
    AhpInitializeParams,
    AhpInitializeResult,
    AhpNotificationEnvelope,
    ClientTunneledToolSpec,
)
from harness.config import AhpSettings
from harness.orchestration.supervisor import AgentSupervisor
from harness.sessions.manager import SessionManager
from harness.types import FrozenModel, JsonObject, ToolResultSpec


class AhpConnectedClient(FrozenModel):
    """Active AHP client session (e.g. VS Code remoteAgentHosts or TUI)."""

    client_id: str
    protocol_version: str
    subscribed_channels: tuple[str, ...]
    tunneled_tool_names: tuple[str, ...] = ()
    connected_at: datetime


class AhpHostServer:
    """Multi-client AHP WebSocket server synchronizing sessions, shells, and changesets."""

    def __init__(
        self,
        settings: AhpSettings,
        sessions: SessionManager,
        supervisor: AgentSupervisor,
        *,
        default_directory: Path,
    ) -> None:
        raise NotImplementedError

    @property
    def ws_endpoint_url(self) -> str:
        """Return `ws://<host>:<port>/ahp` endpoint for VS Code remoteAgentHosts."""
        raise NotImplementedError

    async def start(self) -> None:
        """Bind and start the AHP WebSocket listener."""
        raise NotImplementedError

    async def stop(self) -> None:
        """Close all client WebSocket streams and shut down the AHP listener."""
        raise NotImplementedError

    def list_clients(self) -> list[AhpConnectedClient]:
        """List currently attached and synchronized AHP clients."""
        raise NotImplementedError

    async def handle_initialize(self, params: AhpInitializeParams) -> AhpInitializeResult:
        """Negotiate protocol version and return initial subscribed channel snapshots."""
        raise NotImplementedError

    async def handle_command(
        self,
        client_id: str,
        envelope: AhpCommandEnvelope,
    ) -> JsonObject:
        """Dispatch a channel-scoped AHP JSON-RPC command and return its result."""
        raise NotImplementedError

    async def register_tunneled_tool(self, spec: ClientTunneledToolSpec) -> None:
        """Expose a client-defined local tool to remote sessions on this host."""
        raise NotImplementedError

    async def invoke_tunneled_tool(
        self,
        client_id: str,
        tool_name: str,
        arguments: JsonObject,
    ) -> ToolResultSpec:
        """Tunnel a tool execution request back to the originating AHP client."""
        raise NotImplementedError

    async def broadcast(self, notification: AhpNotificationEnvelope) -> int:
        """Push a sequenced channel update to all clients subscribed to its URI."""
        raise NotImplementedError
