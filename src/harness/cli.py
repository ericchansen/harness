"""Layer 3 pydantic-settings BaseSettings + CliApp native CLI entry point."""

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field
from pydantic_settings import (
    BaseSettings,
    CliApp,
    CliImplicitFlag,
    CliPositionalArg,
    CliSubCommand,
    SettingsConfigDict,
)

from harness.evolution.evolve import EvolutionTargetKind
from harness.review.critic import DiffScope
from harness.types import DreamId, ExecutionMode, MemoryScope, SessionId


class ChatCommand(BaseModel):
    """Start an interactive REPL session or execute a headless one-shot prompt."""

    prompt: CliPositionalArg[str | None] = Field(
        default=None,
        description="Optional one-shot prompt; omit to launch interactive REPL.",
    )
    resume: SessionId | None = Field(
        default=None,
        description="Resume an existing session by ID.",
    )
    mode: ExecutionMode = Field(
        default=ExecutionMode.INTERACTIVE,
        description="Initial execution mode (plan, interactive, autopilot).",
    )
    model: str | None = Field(
        default=None,
        description="Override primary model ID.",
    )

    async def cli_cmd(self) -> None:
        """Run interactive TUI or one-shot headless session."""
        raise NotImplementedError


class SessionsCommand(BaseModel):
    """Search, query, or inspect cross-session history in session_index.db."""

    query: CliPositionalArg[str | None] = Field(
        default=None,
        description="Full-text FTS5 query across turns, summaries, and checkpoints.",
    )
    repo: str | None = Field(default=None, description="Filter by owner/repo.")
    file: str | None = Field(default=None, description="Filter by touched file path.")
    sql: str | None = Field(default=None, description="Execute read-only SQL query.")
    sync: CliImplicitFlag[bool] = Field(
        default=False,
        description="Incrementally sync events.jsonl files before querying.",
    )

    async def cli_cmd(self) -> None:
        """Execute cross-session search or SQL query."""
        raise NotImplementedError


class ModelsCommand(BaseModel):
    """List available Copilot and BYOK models and role assignments."""

    include_utility: CliImplicitFlag[bool] = Field(
        default=False,
        description="Include background compaction/utility models.",
    )

    async def cli_cmd(self) -> None:
        """Display model catalog and active ModelRouter bindings."""
        raise NotImplementedError


class PluginsCommand(BaseModel):
    """Inspect or validate Agent Plugins 1.0 bundles and OpenCode Python plugins."""

    action: Literal["list", "check", "reload"] = Field(
        default="list",
        description="Plugin operation to perform.",
    )

    async def cli_cmd(self) -> None:
        """Execute plugin catalog operation."""
        raise NotImplementedError


class McpCommand(BaseModel):
    """Expose harness tools as an MCP server or inspect mounted MCP servers."""

    action: Literal["list", "serve-stdio", "serve-http"] = Field(
        default="list",
        description="List configured MCP mounts or start FastMCP server.",
    )
    host: str = Field(default="127.0.0.1", description="Bind host for serve-http.")
    port: int = Field(default=8766, description="Bind port for serve-http.")

    async def cli_cmd(self) -> None:
        """Run MCP inspection or server mode."""
        raise NotImplementedError


class ServeCommand(BaseModel):
    """Run headless HarnessHost serving AHP (VS Code remoteAgentHosts) and A2A mesh."""

    host: str = Field(default="127.0.0.1", description="Bind address.")
    port: int = Field(default=8765, description="WebSocket/HTTP port for AHP and A2A.")
    enable_a2a: CliImplicitFlag[bool] = Field(
        default=True,
        description="Mount inbound A2A AgentCard and task endpoints.",
    )

    async def cli_cmd(self) -> None:
        """Start long-lived AHP and A2A host daemon."""
        raise NotImplementedError


class ReviewCommand(BaseModel):
    """Run cross-family rubber-duck critique or multi-model council diff review."""

    scope: DiffScope = Field(
        default=DiffScope.BRANCH,
        description="Git diff scope (unstaged, staged, branch).",
    )
    base: str | None = Field(default=None, description="Optional merge-base git ref.")
    security: CliImplicitFlag[bool] = Field(
        default=False,
        description="Focus strictly on exploitable security vulnerabilities.",
    )
    models: list[str] = Field(
        default_factory=list,
        description="Explicit council model IDs; omit for automatic cross-family critic.",
    )

    async def cli_cmd(self) -> None:
        """Run adversarial diff or security review council."""
        raise NotImplementedError


class MemoryCommand(BaseModel):
    """Inspect Mem0 memory status, search memories, read an item, or view history."""

    action: Literal["status", "search", "list", "get", "history", "delete"] = Field(
        default="status",
        description="Mem0 memory store operation.",
    )
    target: str | None = Field(
        default=None,
        description="Search query or Mem0 memory ID.",
    )
    scope: MemoryScope | None = Field(
        default=None,
        description="Optional user, project, or session scope filter.",
    )

    async def cli_cmd(self) -> None:
        """Run memory inspection or search operation."""
        raise NotImplementedError


class DreamCommand(BaseModel):
    """Consolidate undreamed sessions, verify citations, update Mem0 memories, or undo."""

    scope: MemoryScope | None = Field(
        default=None,
        description="Consolidate user, project, session, or all scopes.",
    )
    steer: str | None = Field(
        default=None,
        description="Optional instructions steering Dream consolidation.",
    )
    dry_run: CliImplicitFlag[bool] = Field(
        default=False,
        description="Preview proposed Mem0 memory mutations without writing.",
    )
    undo: CliImplicitFlag[bool] = Field(
        default=False,
        description="Roll back the latest (or --dream-id) Dream snapshot.",
    )
    dream_id: DreamId | None = Field(
        default=None,
        description="Specific Dream snapshot ID to roll back with --undo.",
    )
    auto: CliImplicitFlag[bool] = Field(
        default=False,
        description="Internal flag used by detached idle auto-dream workers.",
    )

    async def cli_cmd(self) -> None:
        """Run or roll back a Dream consolidation pass."""
        raise NotImplementedError


class EvolveCommand(BaseModel):
    """Self-modify harness in an isolated worktree, verify with critic + tests, and reload."""

    goal: CliPositionalArg[str] = Field(
        description="Capability, plugin, skill, or panel to build and hot-reload.",
    )
    kind: EvolutionTargetKind = Field(
        default=EvolutionTargetKind.PYTHON_PLUGIN,
        description="Artifact type to evolve.",
    )
    auto_apply: CliImplicitFlag[bool] = Field(
        default=False,
        description="Merge and hot-reload automatically once pytest and rubber_duck pass.",
    )

    async def cli_cmd(self) -> None:
        """Execute worktree self-evolution pipeline."""
        raise NotImplementedError


class EvalCommand(BaseModel):
    """Run YAML/JSON benchmark suites to detect regressions across harness changes."""

    suite: CliPositionalArg[Path] = Field(description="Path to benchmark suite file.")
    label: str = Field(default="candidate", description="Label for this evaluation run.")
    compare_to: Path | None = Field(
        default=None,
        description="Optional baseline EvalSuiteReport JSON path to diff against.",
    )

    async def cli_cmd(self) -> None:
        """Execute benchmark suite and optional regression comparison."""
        raise NotImplementedError


class HarnessCli(BaseSettings):
    """Self-evolving coding agent harness CLI generated from pydantic-settings models."""

    model_config = SettingsConfigDict(
        cli_prog_name="harness",
        cli_kebab_case=True,
        cli_avoid_json=True,
        cli_use_class_docs_for_groups=True,
        env_prefix="HARNESS_",
        extra="forbid",
    )

    workspace: Path | None = Field(
        default=None,
        description="Override working directory (defaults to current directory).",
    )
    profile: str | None = Field(
        default=None,
        description="Named configuration/authentication profile.",
    )

    chat: CliSubCommand[ChatCommand]
    sessions: CliSubCommand[SessionsCommand]
    models: CliSubCommand[ModelsCommand]
    plugins: CliSubCommand[PluginsCommand]
    mcp: CliSubCommand[McpCommand]
    serve: CliSubCommand[ServeCommand]
    review: CliSubCommand[ReviewCommand]
    memory: CliSubCommand[MemoryCommand]
    dream: CliSubCommand[DreamCommand]
    evolve: CliSubCommand[EvolveCommand]
    eval: CliSubCommand[EvalCommand]

    def cli_cmd(self) -> None:
        """Dispatch the selected pydantic-settings subcommand."""
        CliApp.run_subcommand(self)


def main(args: list[str] | None = None) -> None:
    """Entry point invoked by the `harness` console script."""
    CliApp.run(HarnessCli, cli_args=args)
