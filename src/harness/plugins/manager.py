"""Layer 2 dual-format plugin manager: OpenCode Python plugins + Agent Plugins 1.0 bundles."""

from collections.abc import Awaitable, Callable, Sequence
from pathlib import Path
from typing import Literal, Protocol, runtime_checkable

from pydantic import BaseModel, Field

from harness.config import HarnessConfig, PluginSettings
from harness.memory.store import MemoryStore
from harness.plugins.hooks import HookBus
from harness.sdkadapter import SdkCustomizationPaths, SdkMcpServerMount
from harness.types import FrozenModel, PluginId, ReasoningEffort, SessionId


class SkillDescriptor(FrozenModel):
    """Parsed metadata from a progressive-disclosure skills/*/SKILL.md file."""

    name: str
    description: str
    skill_md_path: Path
    plugin_id: PluginId | None = None


class AgentPersonaSpec(FrozenModel):
    """Custom subagent definition loaded from agents/*.agent.md or code plugins."""

    name: str
    description: str
    system_prompt: str
    model_id: str | None = None
    reasoning_effort: ReasoningEffort | None = None
    allowed_tools: tuple[str, ...] | None = None
    plugin_id: PluginId | None = None


class SlashPromptSpec(FrozenModel):
    """Template slash command loaded from commands/*.md in a plugin bundle."""

    name: str
    description: str
    prompt_template: str
    plugin_id: PluginId | None = None


class ShellHookBinding(FrozenModel):
    """Declarative subprocess hook loaded from hooks.json in a plugin bundle."""

    event_name: Literal[
        "SessionStart",
        "UserPromptSubmit",
        "PreToolUse",
        "PostToolUse",
        "Stop",
    ]
    command: str
    matcher: str | None = None
    timeout_seconds: float = 30.0
    working_directory: Path | None = None


class LspServerSpec(FrozenModel):
    """Language server configuration loaded from lsp.json in a plugin bundle."""

    language_id: str
    command: str
    args: tuple[str, ...] = ()
    file_extensions: tuple[str, ...] = ()
    env: dict[str, str] = Field(default_factory=dict)


class BundleManifest(FrozenModel):
    """Parsed Agent Plugins 1.0 or legacy Copilot/Claude plugin.json manifest."""

    plugin_id: PluginId
    name: str
    version: str = "0.0.0"
    description: str = ""
    root_dir: Path
    skills: tuple[SkillDescriptor, ...] = ()
    agents: tuple[AgentPersonaSpec, ...] = ()
    commands: tuple[SlashPromptSpec, ...] = ()
    shell_hooks: tuple[ShellHookBinding, ...] = ()
    mcp_servers: tuple[SdkMcpServerMount, ...] = ()
    lsp_servers: tuple[LspServerSpec, ...] = ()


class CustomToolDef[P: BaseModel, R: BaseModel](FrozenModel):
    """Typed custom tool registered in-process by an OpenCode-style Python plugin."""

    name: str
    description: str
    args_schema: type[P]
    result_schema: type[R]
    read_only: bool = False
    handler: Callable[[P, SessionId], Awaitable[R]]


class SlashCommandDef(FrozenModel):
    """Interactive slash command registered by a Python code plugin."""

    name: str
    description: str
    handler: Callable[[str, SessionId], Awaitable[str | None]]


@runtime_checkable
class PluginContext(Protocol):
    """Capabilities injected into an OpenCode-style HarnessPlugin during setup."""

    @property
    def plugin_id(self) -> PluginId: ...

    @property
    def workspace_dir(self) -> Path: ...

    @property
    def config(self) -> HarnessConfig: ...

    @property
    def hooks(self) -> HookBus: ...

    @property
    def memory(self) -> MemoryStore: ...

    def register_tool[P: BaseModel, R: BaseModel](
        self,
        tool: CustomToolDef[P, R],
    ) -> None: ...

    def register_command(self, command: SlashCommandDef) -> None: ...

    def register_agent(self, persona: AgentPersonaSpec) -> None: ...


@runtime_checkable
class HarnessPlugin(Protocol):
    """Contract implemented by programmable Python plugins (.harness/plugins/*.py)."""

    @property
    def plugin_id(self) -> PluginId: ...

    async def setup(self, ctx: PluginContext) -> None: ...

    async def teardown(self) -> None: ...


class PluginDescriptor(FrozenModel):
    """Discovered plugin candidate prior to wildcard enable/disable resolution."""

    plugin_id: PluginId
    kind: Literal["python_module", "entry_point", "bundle"]
    source_path: Path | None = None
    entry_point_name: str | None = None
    mandatory_policy: bool = False


class LoadedPluginCatalog(FrozenModel):
    """Snapshot of all active bundles, code plugins, tools, agents, and commands."""

    enabled_plugins: tuple[PluginDescriptor, ...]
    bundles: tuple[BundleManifest, ...]
    personas: tuple[AgentPersonaSpec, ...]
    skills: tuple[SkillDescriptor, ...]
    lsp_servers: tuple[LspServerSpec, ...]
    custom_tool_names: tuple[str, ...]
    slash_command_names: tuple[str, ...]


class HotReloadReport(FrozenModel):
    """Summary of plugins and declarations swapped during a live hot-reload."""

    reloaded_plugins: tuple[PluginId, ...]
    added_tools: tuple[str, ...]
    removed_tools: tuple[str, ...]
    errors: tuple[str, ...] = ()


class PluginManager:
    """Discovers, filters, loads, and hot-reloads bundles and Python code plugins."""

    def __init__(
        self,
        settings: PluginSettings,
        hooks: HookBus,
        memory: MemoryStore,
        *,
        workspace_dir: Path,
    ) -> None:
        raise NotImplementedError

    def discover(self) -> list[PluginDescriptor]:
        """Scan user/workspace plugin dirs, entry_points, and Copilot bundle paths."""
        raise NotImplementedError

    def resolve_enabled(
        self,
        discovered: Sequence[PluginDescriptor],
        rules: Sequence[str],
    ) -> list[PluginDescriptor]:
        """Apply ordered OpenCode-style wildcard rules ('*', '-foo', 'acme.*')."""
        raise NotImplementedError

    async def load_all(self, config: HarnessConfig) -> LoadedPluginCatalog:
        """Load enabled bundles and invoke setup(ctx) on enabled Python plugins."""
        raise NotImplementedError

    def to_sdk_customizations(self) -> SdkCustomizationPaths:
        """Export bundle directories for CopilotSession native customization loading."""
        raise NotImplementedError

    def to_sdk_mcp_mounts(self) -> tuple[SdkMcpServerMount, ...]:
        """Export merged MCP server mounts across workspace and enabled bundles."""
        raise NotImplementedError

    async def hot_reload(
        self,
        changed_paths: Sequence[Path],
        config: HarnessConfig,
    ) -> HotReloadReport:
        """Atomically teardown, reload, and re-register modified plugins and skills."""
        raise NotImplementedError

    async def teardown_all(self) -> None:
        """Invoke teardown() on all loaded Python plugins and clear HookBus bindings."""
        raise NotImplementedError
