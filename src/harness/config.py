"""Layer 0 layered TOML, environment, and workspace configuration models."""

from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from harness.types import (
    ExecutionMode,
    FrozenModel,
    PermissionAction,
    ReasoningEffort,
)


class CompactionSettings(FrozenModel):
    """Infinite-session compaction watermarks and pre-compaction flush settings."""

    enabled: bool = True
    background_threshold: float = Field(default=0.80, ge=0.10, le=0.99)
    buffer_exhaustion_threshold: float = Field(default=0.95, ge=0.20, le=1.00)
    flush_to_memory: bool = True


class ModelSlotSpec(FrozenModel):
    """Model selection preference for a single cognitive ModelRole."""

    model_id: str = "auto"
    reasoning_effort: ReasoningEffort | None = None
    cross_family_from_primary: bool = False
    provider_name: str | None = None


class ByokProviderConfig(FrozenModel):
    """Bring-your-own-key provider passed to Copilot SDK inference.providers."""

    name: str
    wire_protocol: Literal["openai_responses", "openai_chat", "anthropic_messages"]
    base_url: str
    api_key_env: str


class ModelRoutingSettings(FrozenModel):
    """Role-based model assignments across primary, critic, review, and dreaming."""

    primary: ModelSlotSpec = Field(default_factory=ModelSlotSpec)
    explore: ModelSlotSpec = Field(
        default_factory=lambda: ModelSlotSpec(reasoning_effort=ReasoningEffort.LOW)
    )
    critic: ModelSlotSpec = Field(
        default_factory=lambda: ModelSlotSpec(
            reasoning_effort=ReasoningEffort.HIGH,
            cross_family_from_primary=True,
        )
    )
    reviewer: ModelSlotSpec = Field(
        default_factory=lambda: ModelSlotSpec(
            reasoning_effort=ReasoningEffort.HIGH,
            cross_family_from_primary=True,
        )
    )
    compactor: ModelSlotSpec = Field(default_factory=ModelSlotSpec)
    dreamer: ModelSlotSpec = Field(
        default_factory=lambda: ModelSlotSpec(reasoning_effort=ReasoningEffort.HIGH)
    )
    providers: tuple[ByokProviderConfig, ...] = ()


class PermissionRuleConfig(FrozenModel):
    """Declarative tool, path, or shell prefix permission rule."""

    tool_glob: str
    path_glob: str | None = None
    command_prefix: str | None = None
    action: PermissionAction


class MemorySettings(FrozenModel):
    """Configuration and budgets for the open-source Mem0 memory subsystem."""

    user_id: str = "default"
    collection_name: str = "harness_memories"
    vector_provider: str = "qdrant"
    enable_graph: bool = False
    disable_telemetry: bool = True
    core_prompt_max_bytes: int = 4096
    reject_secrets: bool = True


class DreamSettings(FrozenModel):
    """Thresholds, lockfile cooldowns, and safety gates for Dreaming."""

    auto_enabled: bool = True
    min_undreamed_sessions: int = 5
    cooldown_seconds: int = 14400
    max_sessions_per_dream: int = 50
    require_critic_sanity_check: bool = True
    synthesize_candidate_skills: bool = True


class PluginSettings(FrozenModel):
    """Discovery directories, OpenCode-style wildcard filters, and MCP budgets."""

    rules: tuple[str, ...] = ("*",)
    plugin_dirs: tuple[Path, ...] = ()
    include_copilot_installed_plugins: bool = True
    hot_reload: bool = True
    max_eager_mcp_tools: int = 24
    large_tool_output_bytes: int = 65536


class AhpSettings(FrozenModel):
    """Agent Host Protocol WebSocket listener configuration."""

    enabled: bool = True
    host: str = "127.0.0.1"
    port: int = 8765
    require_bearer_token: bool = True


class A2APeerEndpoint(FrozenModel):
    """Configured remote Agent2Agent peer endpoint."""

    name: str
    base_url: str
    bearer_token_env: str | None = None


class A2ASettings(FrozenModel):
    """Inbound and outbound Agent2Agent mesh settings."""

    enabled: bool = True
    mount_path: str = "/a2a"
    peers: tuple[A2APeerEndpoint, ...] = ()


class HarnessConfig(BaseSettings):
    """Root harness configuration layered across defaults, TOML, and HARNESS_* env vars."""

    model_config = SettingsConfigDict(
        env_prefix="HARNESS_",
        env_nested_delimiter="__",
        extra="forbid",
    )

    home_dir: Path = Field(default_factory=lambda: Path.home() / ".harness")
    copilot_state_dir: Path = Field(
        default_factory=lambda: Path.home() / ".copilot" / "session-state"
    )
    default_mode: ExecutionMode = ExecutionMode.INTERACTIVE
    compaction: CompactionSettings = Field(default_factory=CompactionSettings)
    routing: ModelRoutingSettings = Field(default_factory=ModelRoutingSettings)
    permissions: tuple[PermissionRuleConfig, ...] = ()
    memory: MemorySettings = Field(default_factory=MemorySettings)
    dream: DreamSettings = Field(default_factory=DreamSettings)
    plugins: PluginSettings = Field(default_factory=PluginSettings)
    ahp: AhpSettings = Field(default_factory=AhpSettings)
    a2a: A2ASettings = Field(default_factory=A2ASettings)


def load_layered_config(
    workspace_dir: Path | None = None,
    *,
    profile: str | None = None,
) -> HarnessConfig:
    """Load merged configuration from user TOML, workspace TOML, and environment."""
    raise NotImplementedError
