"""Layer 3 Agent Host Protocol (AHP) channel URIs, commands, and tunneled tool models."""

from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import Literal

from pydantic import Field

from harness.types import FrozenModel, JsonObject, JsonValue, SessionId


class AhpChannelKind(StrEnum):
    """Standard subscribable channel families defined by Agent Host Protocol."""

    ROOT = "ahp-root"
    SESSION = "ahp-session"
    CHAT = "ahp-chat"
    TERMINAL = "ahp-terminal"
    CHANGESET = "ahp-changeset"
    AUTOMATIONS = "ahp-automations"
    OTLP = "ahp-otlp"


class AhpEnvironmentInfo(FrozenModel):
    """Host environment descriptor returned during the AHP initialize handshake."""

    host_name: str
    os_platform: Literal["windows", "linux", "darwin"]
    path_style: Literal["windows", "posix"]
    default_directory: Path


class AhpChannelSnapshot(FrozenModel):
    """Immutable state snapshot for a subscribed AHP channel URI."""

    channel: str
    server_seq: int
    state: JsonObject = Field(default_factory=dict)


class AhpInitializeParams(FrozenModel):
    """Client -> Server `initialize` parameters scoped to `ahp-root://`."""

    channel: Literal["ahp-root://"] = "ahp-root://"
    client_id: str
    protocol_versions: tuple[str, ...]
    initial_subscriptions: tuple[str, ...] = ()
    locale: str | None = None


class AhpInitializeResult(FrozenModel):
    """Server -> Client `initialize` handshake response."""

    protocol_version: str
    server_seq: int
    snapshots: tuple[AhpChannelSnapshot, ...] = ()
    environment: AhpEnvironmentInfo


class AhpCreateSessionParams(FrozenModel):
    """Client -> Server `createSession` command parameters."""

    channel: str
    working_directory: Path | None = None
    model_id: str | None = None
    progress_token: str | None = None


class AhpResourceReadParams(FrozenModel):
    """Bidirectional `resourceRead` request (client->server or server->client)."""

    channel: Literal["ahp-root://"] = "ahp-root://"
    uri: str
    byte_offset: int = 0
    max_bytes: int | None = None


class AhpResourceWriteParams(FrozenModel):
    """Bidirectional `resourceWrite` request for remote or tunneled filesystems."""

    channel: Literal["ahp-root://"] = "ahp-root://"
    uri: str
    content_base64: str
    create_parents: bool = True


class ClientTunneledToolSpec(FrozenModel):
    """Tool schema published by an attached AHP client and tunneled over WebSocket."""

    client_id: str
    tool_name: str
    description: str
    input_json_schema: JsonObject
    read_only: bool = False


class AhpCommandEnvelope(FrozenModel):
    """Inbound JSON-RPC 2.0 request envelope routed by `params.channel`."""

    jsonrpc: Literal["2.0"] = "2.0"
    request_id: str | int
    method: str
    channel: str
    params: JsonObject = Field(default_factory=dict)


class AhpNotificationEnvelope(FrozenModel):
    """Outbound JSON-RPC 2.0 channel state or action notification."""

    jsonrpc: Literal["2.0"] = "2.0"
    method: str
    channel: str
    server_seq: int
    payload: dict[str, JsonValue] = Field(default_factory=dict)
    emitted_at: datetime


def format_session_channel(session_id: SessionId) -> str:
    """Format canonical `ahp-session:/<uuid>` URI for a SessionId."""
    raise NotImplementedError
