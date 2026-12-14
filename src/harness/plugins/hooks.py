"""Layer 2 typed lifecycle HookBus bridging Copilot SDK hooks and OpenCode plugins."""

from collections.abc import Awaitable, Callable
from enum import StrEnum
from pathlib import Path
from typing import Literal

from pydantic import Field

from harness.memory.store import MemoryWriteRequest
from harness.sdkadapter import CompactionSummary, UnsubscribeCallable
from harness.types import (
    AgentId,
    ContentPart,
    DreamId,
    ExecutionMode,
    FrozenModel,
    JsonObject,
    MemoryScope,
    PermissionAction,
    PluginId,
    SessionId,
    ToolCallId,
)


class HookKind(StrEnum):
    """Lifecycle hook phases exposed to programmable and bundle plugins."""

    SESSION_START = "session.start"
    SESSION_END = "session.end"
    MODE_CHANGED = "mode.changed"
    PROMPT_TRANSFORM = "prompt.transform"
    SYSTEM_SECTIONS = "session.system_sections"
    PRE_TOOL_USE = "tool.execute.before"
    PRE_MCP_TOOL = "mcp.execute.before"
    POST_TOOL_USE = "tool.execute.after"
    COMPACTION = "session.compaction"
    SHELL_ENV = "shell.env"
    SUBAGENT_START = "subagent.start"
    SUBAGENT_STOP = "subagent.stop"
    MEMORY_WRITE = "memory.write"
    DREAM_BEFORE = "dream.before"
    DREAM_AFTER = "dream.after"


class SessionLifecycleHookEvent(FrozenModel):
    """Payload fired on session.start, session.end, or mode.changed."""

    session_id: SessionId
    working_directory: Path
    mode: ExecutionMode
    phase: Literal["start", "end", "mode_changed"]


class PromptTransformEvent(FrozenModel):
    """Payload fired when a user prompt is submitted prior to model execution."""

    session_id: SessionId
    mode: ExecutionMode
    prompt: str


class PromptTransformMutation(FrozenModel):
    """Optional prompt rewrite returned by a prompt.transform handler."""

    prompt: str | None = None
    prepend_context: str | None = None


class SystemSectionsEvent(FrozenModel):
    """Payload fired when assembling custom system-message sections for a session."""

    session_id: SessionId
    working_directory: Path
    mode: ExecutionMode
    sections: dict[str, str] = Field(default_factory=dict)


class SystemSectionsMutation(FrozenModel):
    """Updated or appended named system-prompt sections."""

    sections: dict[str, str] = Field(default_factory=dict)


class PreToolUseEvent(FrozenModel):
    """Payload fired before a built-in, custom, or MCP tool executes."""

    session_id: SessionId
    agent_id: AgentId | None = None
    mode: ExecutionMode
    call_id: ToolCallId
    tool_name: str
    is_mcp: bool = False
    mcp_server: str | None = None
    arguments: JsonObject = Field(default_factory=dict)


class PreToolUseDecision(FrozenModel):
    """Policy decision and optional argument rewrite returned before tool execution."""

    action: PermissionAction = PermissionAction.ALLOW_ONCE
    reason: str | None = None
    updated_arguments: JsonObject | None = None


class PostToolUseEvent(FrozenModel):
    """Payload fired after a tool completes or fails."""

    session_id: SessionId
    call_id: ToolCallId
    tool_name: str
    arguments: JsonObject = Field(default_factory=dict)
    content: tuple[ContentPart, ...] = ()
    is_error: bool = False


class PostToolUseMutation(FrozenModel):
    """Optional output replacement or redaction returned after tool execution."""

    replacement_content: tuple[ContentPart, ...] | None = None


class CompactionHookEvent(FrozenModel):
    """Payload fired around SDK infinite-session compaction."""

    session_id: SessionId
    stage: Literal["before", "after"]
    pre_tokens: int
    summary: CompactionSummary | None = None


class ShellEnvHookEvent(FrozenModel):
    """Payload fired when constructing environment variables for a shell command."""

    session_id: SessionId
    cwd: Path
    env: dict[str, str] = Field(default_factory=dict)


class ShellEnvMutation(FrozenModel):
    """Environment variable additions or removals returned by shell.env hooks."""

    set_vars: dict[str, str] = Field(default_factory=dict)
    unset_vars: tuple[str, ...] = ()


class SubagentStartEvent(FrozenModel):
    """Payload fired before a child subagent session starts."""

    parent_session_id: SessionId
    agent_id: AgentId
    agent_type: str
    prompt: str


class SubagentStartMutation(FrozenModel):
    """Optional prompt augmentation returned before a subagent runs."""

    prepend_context: str | None = None


class SubagentStopEvent(FrozenModel):
    """Payload fired when a child subagent completes its turn."""

    parent_session_id: SessionId
    agent_id: AgentId
    agent_type: str
    output_text: str


class SubagentStopMutation(FrozenModel):
    """Optional response override or follow-up turn request on subagent completion."""

    replacement_output: str | None = None
    follow_up_prompt: str | None = None


class MemoryWriteHookEvent(FrozenModel):
    """Payload fired before persisting a note to MemoryStore."""

    session_id: SessionId | None = None
    request: MemoryWriteRequest


class MemoryWriteHookDecision(FrozenModel):
    """Allow/veto or rewrite decision for an outbound memory write."""

    allow: bool = True
    reason: str | None = None
    updated_request: MemoryWriteRequest | None = None


class DreamHookEvent(FrozenModel):
    """Payload fired before and after a Dream consolidation cycle."""

    dream_id: DreamId
    scope: MemoryScope | None = None
    stage: Literal["before", "after"]
    sessions_considered: int = 0


type AsyncHookFn[E, R] = Callable[[E], Awaitable[R | None]]


class HookBus:
    """Priority-ordered async event bus unifying Python code plugins and shell hooks."""

    def __init__(self) -> None:
        raise NotImplementedError

    def on_lifecycle(
        self,
        plugin_id: PluginId,
        handler: AsyncHookFn[SessionLifecycleHookEvent, None],
        *,
        priority: int = 0,
    ) -> UnsubscribeCallable:
        """Subscribe to session start, end, and mode change notifications."""
        raise NotImplementedError

    def on_prompt_transform(
        self,
        plugin_id: PluginId,
        handler: AsyncHookFn[PromptTransformEvent, PromptTransformMutation],
        *,
        priority: int = 0,
    ) -> UnsubscribeCallable:
        """Subscribe to pre-turn user prompt transformation."""
        raise NotImplementedError

    def on_system_sections(
        self,
        plugin_id: PluginId,
        handler: AsyncHookFn[SystemSectionsEvent, SystemSectionsMutation],
        *,
        priority: int = 0,
    ) -> UnsubscribeCallable:
        """Subscribe to dynamic system-message section assembly."""
        raise NotImplementedError

    def on_pre_tool_use(
        self,
        plugin_id: PluginId,
        handler: AsyncHookFn[PreToolUseEvent, PreToolUseDecision],
        *,
        priority: int = 0,
    ) -> UnsubscribeCallable:
        """Subscribe to pre-execution tool and MCP permission/argument hooks."""
        raise NotImplementedError

    def on_post_tool_use(
        self,
        plugin_id: PluginId,
        handler: AsyncHookFn[PostToolUseEvent, PostToolUseMutation],
        *,
        priority: int = 0,
    ) -> UnsubscribeCallable:
        """Subscribe to post-execution tool output redaction or transformation."""
        raise NotImplementedError

    def on_compaction(
        self,
        plugin_id: PluginId,
        handler: AsyncHookFn[CompactionHookEvent, None],
        *,
        priority: int = 0,
    ) -> UnsubscribeCallable:
        """Subscribe to pre- and post-compaction lifecycle events."""
        raise NotImplementedError

    def on_shell_env(
        self,
        plugin_id: PluginId,
        handler: AsyncHookFn[ShellEnvHookEvent, ShellEnvMutation],
        *,
        priority: int = 0,
    ) -> UnsubscribeCallable:
        """Subscribe to shell environment variable customization."""
        raise NotImplementedError

    def on_subagent_start(
        self,
        plugin_id: PluginId,
        handler: AsyncHookFn[SubagentStartEvent, SubagentStartMutation],
        *,
        priority: int = 0,
    ) -> UnsubscribeCallable:
        """Subscribe to subagent startup prompt augmentation."""
        raise NotImplementedError

    def on_subagent_stop(
        self,
        plugin_id: PluginId,
        handler: AsyncHookFn[SubagentStopEvent, SubagentStopMutation],
        *,
        priority: int = 0,
    ) -> UnsubscribeCallable:
        """Subscribe to subagent completion output transformation."""
        raise NotImplementedError

    def on_memory_write(
        self,
        plugin_id: PluginId,
        handler: AsyncHookFn[MemoryWriteHookEvent, MemoryWriteHookDecision],
        *,
        priority: int = 0,
    ) -> UnsubscribeCallable:
        """Subscribe to memory write validation and transformation."""
        raise NotImplementedError

    def on_dream(
        self,
        plugin_id: PluginId,
        handler: AsyncHookFn[DreamHookEvent, None],
        *,
        priority: int = 0,
    ) -> UnsubscribeCallable:
        """Subscribe to pre- and post-Dream consolidation hooks."""
        raise NotImplementedError

    def unregister_plugin(self, plugin_id: PluginId) -> int:
        """Remove all hook subscriptions owned by plugin_id during hot-reload."""
        raise NotImplementedError

    async def dispatch_pre_tool_use(self, event: PreToolUseEvent) -> PreToolUseDecision:
        """Run pre-tool handlers in priority order, short-circuiting on DENY."""
        raise NotImplementedError

    async def dispatch_post_tool_use(self, event: PostToolUseEvent) -> PostToolUseMutation:
        """Run post-tool handlers in priority order, chaining output replacements."""
        raise NotImplementedError

    async def dispatch_prompt_transform(
        self,
        event: PromptTransformEvent,
    ) -> PromptTransformMutation:
        """Run prompt transformation handlers in priority order."""
        raise NotImplementedError

    async def dispatch_system_sections(
        self,
        event: SystemSectionsEvent,
    ) -> dict[str, str]:
        """Collect merged custom system prompt sections across active plugins."""
        raise NotImplementedError

    async def dispatch_shell_env(self, event: ShellEnvHookEvent) -> dict[str, str]:
        """Compute effective shell environment variables across shell.env hooks."""
        raise NotImplementedError
