"""Layer 1 isolation boundary around github-copilot-sdk (sole module importing copilot.*)."""

from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Literal, Protocol, runtime_checkable

from pydantic import Field

from harness.config import ByokProviderConfig, CompactionSettings
from harness.types import (
    ExecutionMode,
    FrozenModel,
    JsonObject,
    ModelFamily,
    ReasoningEffort,
    SessionId,
    SteerMode,
    TokenUsage,
    TurnId,
)

if TYPE_CHECKING:
    from copilot import CopilotClient, CopilotSession


class SdkEventEnvelope(FrozenModel):
    """Normalized runtime event emitted by an underlying Copilot SDK session."""

    session_id: SessionId
    event_type: str
    timestamp: datetime
    data: JsonObject = Field(default_factory=dict)


type SdkEventHandler = Callable[[SdkEventEnvelope], None]
type UnsubscribeCallable = Callable[[], None]


class ModelDescriptor(FrozenModel):
    """Capabilities and routing metadata for an available backend model."""

    model_id: str
    display_name: str
    family: ModelFamily
    is_utility: bool = False
    max_prompt_tokens: int | None = None
    max_output_tokens: int | None = None
    supports_tools: bool = True
    supports_vision: bool = False
    supported_efforts: tuple[ReasoningEffort, ...] = ()


class SdkMcpServerMount(FrozenModel):
    """Declarative stdio or HTTP MCP server passed into CopilotSession creation."""

    name: str
    transport: Literal["stdio", "http", "sse"]
    command: str | None = None
    args: tuple[str, ...] = ()
    url: str | None = None
    env: dict[str, str] = Field(default_factory=dict)
    headers: dict[str, str] = Field(default_factory=dict)
    defer_tools: bool = False
    timeout_seconds: float = 60.0


class SdkCustomizationPaths(FrozenModel):
    """Agent Plugins 1.0 and customization directories mounted on a session."""

    plugin_directories: tuple[Path, ...] = ()
    skill_directories: tuple[Path, ...] = ()
    agent_directories: tuple[Path, ...] = ()
    hook_directories: tuple[Path, ...] = ()
    instruction_directories: tuple[Path, ...] = ()
    disabled_skills: tuple[str, ...] = ()


class SessionCreateSpec(FrozenModel):
    """Typed session creation payload passed to CopilotRuntimeProtocol."""

    session_id: SessionId | None = None
    name: str | None = None
    working_directory: Path
    model_id: str
    reasoning_effort: ReasoningEffort | None = None
    mode: ExecutionMode = ExecutionMode.INTERACTIVE
    system_sections: dict[str, str] = Field(default_factory=dict)
    available_tools: tuple[str, ...] | None = None
    excluded_tools: tuple[str, ...] = ()
    compaction: CompactionSettings = Field(default_factory=CompactionSettings)
    large_output_max_bytes: int = 65536
    enable_tool_search: bool = True
    customizations: SdkCustomizationPaths = Field(default_factory=SdkCustomizationPaths)
    mcp_servers: tuple[SdkMcpServerMount, ...] = ()
    byok_providers: tuple[ByokProviderConfig, ...] = ()


class SessionResumeSpec(FrozenModel):
    """Overrides applied when warm-resuming a persisted session."""

    working_directory: Path | None = None
    model_id: str | None = None
    reasoning_effort: ReasoningEffort | None = None
    system_sections: dict[str, str] | None = None
    excluded_tools: tuple[str, ...] | None = None
    customizations: SdkCustomizationPaths | None = None
    mcp_servers: tuple[SdkMcpServerMount, ...] | None = None


class SdkSessionMetadata(FrozenModel):
    """Lightweight session metadata returned by runtime session listing."""

    session_id: SessionId
    working_directory: Path | None = None
    repository: str | None = None
    branch: str | None = None
    summary: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


class SessionMetadataFilter(FrozenModel):
    """Filter criteria when enumerating sessions from the SDK runtime."""

    repository: str | None = None
    working_directory: Path | None = None
    branch: str | None = None


class CompactionSummary(FrozenModel):
    """Metrics and checkpoint location produced by an SDK compaction pass."""

    compaction_id: str
    pre_tokens: int
    post_tokens: int
    messages_removed: int
    summary_content: str
    checkpoint_number: int | None = None
    checkpoint_path: Path | None = None


@runtime_checkable
class CopilotSessionProtocol(Protocol):
    """Harness-owned session contract abstracting copilot.CopilotSession."""

    @property
    def session_id(self) -> SessionId: ...

    @property
    def workspace_path(self) -> Path | None: ...

    async def send(self, prompt: str, *, mode: SteerMode = SteerMode.QUEUED) -> TurnId: ...

    async def abort(self) -> None: ...

    async def get_mode(self) -> ExecutionMode: ...

    async def set_mode(self, mode: ExecutionMode) -> None: ...

    async def read_plan(self) -> str | None: ...

    async def update_plan(self, content: str) -> None: ...

    async def delete_plan(self) -> None: ...

    async def compact(self) -> CompactionSummary: ...

    async def switch_model(
        self,
        model_id: str,
        *,
        reasoning_effort: ReasoningEffort | None = None,
    ) -> None: ...

    async def get_token_usage(self) -> TokenUsage: ...

    def subscribe(self, handler: SdkEventHandler) -> UnsubscribeCallable: ...

    async def disconnect(self) -> None: ...


@runtime_checkable
class CopilotRuntimeProtocol(Protocol):
    """Harness-owned runtime contract abstracting copilot.CopilotClient."""

    async def start(self) -> None: ...

    async def stop(self) -> None: ...

    async def ping(self) -> float: ...

    async def create_session(self, spec: SessionCreateSpec) -> CopilotSessionProtocol: ...

    async def resume_session(
        self,
        session_id: SessionId,
        spec: SessionResumeSpec | None = None,
    ) -> CopilotSessionProtocol: ...

    async def list_sessions(
        self,
        filter_by: SessionMetadataFilter | None = None,
    ) -> list[SdkSessionMetadata]: ...

    async def delete_session(self, session_id: SessionId) -> bool: ...

    async def list_models(self, *, include_utility: bool = False) -> list[ModelDescriptor]: ...


class CopilotSdkSessionAdapter:
    """Concrete CopilotSessionProtocol shell wrapping copilot.CopilotSession."""

    def __init__(self, raw_session: "CopilotSession") -> None:
        raise NotImplementedError

    @property
    def session_id(self) -> SessionId:
        raise NotImplementedError

    @property
    def workspace_path(self) -> Path | None:
        raise NotImplementedError

    async def send(self, prompt: str, *, mode: SteerMode = SteerMode.QUEUED) -> TurnId:
        raise NotImplementedError

    async def abort(self) -> None:
        raise NotImplementedError

    async def get_mode(self) -> ExecutionMode:
        raise NotImplementedError

    async def set_mode(self, mode: ExecutionMode) -> None:
        raise NotImplementedError

    async def read_plan(self) -> str | None:
        raise NotImplementedError

    async def update_plan(self, content: str) -> None:
        raise NotImplementedError

    async def delete_plan(self) -> None:
        raise NotImplementedError

    async def compact(self) -> CompactionSummary:
        raise NotImplementedError

    async def switch_model(
        self,
        model_id: str,
        *,
        reasoning_effort: ReasoningEffort | None = None,
    ) -> None:
        raise NotImplementedError

    async def get_token_usage(self) -> TokenUsage:
        raise NotImplementedError

    def subscribe(self, handler: SdkEventHandler) -> UnsubscribeCallable:
        raise NotImplementedError

    async def disconnect(self) -> None:
        raise NotImplementedError


class CopilotSdkRuntimeAdapter:
    """Concrete CopilotRuntimeProtocol shell wrapping in-process FFI CopilotClient."""

    def __init__(
        self,
        *,
        use_in_process_ffi: bool = True,
        github_token: str | None = None,
    ) -> None:
        raise NotImplementedError

    @property
    def raw_client(self) -> "CopilotClient":
        raise NotImplementedError

    async def start(self) -> None:
        raise NotImplementedError

    async def stop(self) -> None:
        raise NotImplementedError

    async def ping(self) -> float:
        raise NotImplementedError

    async def create_session(self, spec: SessionCreateSpec) -> CopilotSessionProtocol:
        raise NotImplementedError

    async def resume_session(
        self,
        session_id: SessionId,
        spec: SessionResumeSpec | None = None,
    ) -> CopilotSessionProtocol:
        raise NotImplementedError

    async def list_sessions(
        self,
        filter_by: SessionMetadataFilter | None = None,
    ) -> list[SdkSessionMetadata]:
        raise NotImplementedError

    async def delete_session(self, session_id: SessionId) -> bool:
        raise NotImplementedError

    async def list_models(self, *, include_utility: bool = False) -> list[ModelDescriptor]:
        raise NotImplementedError
