"""Layer 3 decoupled HarnessHost composition root wiring all harness subsystems."""

from pathlib import Path
from types import TracebackType
from typing import Self

from harness.a2a.client import A2AClientBridge
from harness.a2a.server import A2AHostServer
from harness.ahp.server import AhpHostServer
from harness.config import HarnessConfig
from harness.dreaming.engine import DreamRunner
from harness.dreaming.scheduler import DreamScheduler
from harness.eval.runner import EvalRunner
from harness.evolution.evolve import SelfEvolver
from harness.evolution.hotreload import HotReloadWatcher
from harness.guards.checkpoints import ShadowCheckpointStore
from harness.guards.fileguard import FileEditGuard
from harness.guards.shellguard import ShellExecutionGuard
from harness.memory.store import MemoryStore
from harness.orchestration.router import ModelRouter
from harness.orchestration.supervisor import AgentSupervisor
from harness.orchestration.worktree import WorktreeManager
from harness.panels.canvas import PanelCanvasServer
from harness.plugins.hooks import HookBus
from harness.plugins.manager import PluginManager
from harness.review.critic import AdversarialReviewer
from harness.sdkadapter import CopilotRuntimeProtocol
from harness.sessions.index import CrossSessionIndex
from harness.sessions.manager import SessionManager
from harness.types import CoordinatorToken


class HarnessHost:
    """Central UI-agnostic host owning runtime, sessions, plugins, memory, and protocols."""

    def __init__(
        self,
        config: HarnessConfig,
        runtime: CopilotRuntimeProtocol,
        *,
        workspace_dir: Path,
    ) -> None:
        raise NotImplementedError

    @classmethod
    def from_config(
        cls,
        config: HarnessConfig,
        *,
        workspace_dir: Path | None = None,
    ) -> Self:
        """Construct a production HarnessHost backed by in-process FFI CopilotClient."""
        raise NotImplementedError

    @property
    def config(self) -> HarnessConfig:
        """Active layered configuration."""
        raise NotImplementedError

    @property
    def coordinator_token(self) -> CoordinatorToken:
        """Root coordinator token authorizing verified worktree changeset merges."""
        raise NotImplementedError

    @property
    def file_guard(self) -> FileEditGuard:
        """Optimistic file-stamp and plan-mode write guard."""
        raise NotImplementedError

    @property
    def shell_guard(self) -> ShellExecutionGuard:
        """Shell environment builder and command policy guard."""
        raise NotImplementedError

    @property
    def checkpoints(self) -> ShadowCheckpointStore:
        """Shadow GIT_INDEX_FILE checkpoint and worktree-fork store."""
        raise NotImplementedError

    @property
    def session_index(self) -> CrossSessionIndex:
        """SQLite WAL + FTS5 cross-session search store."""
        raise NotImplementedError

    @property
    def memory(self) -> MemoryStore:
        """Three-tier Markdown + FTS5 [[wiki-links]] memory store."""
        raise NotImplementedError

    @property
    def sessions(self) -> SessionManager:
        """Session lifecycle, mode, plan, and compaction coordinator."""
        raise NotImplementedError

    @property
    def hooks(self) -> HookBus:
        """Lifecycle event bus shared across plugins and guards."""
        raise NotImplementedError

    @property
    def plugins(self) -> PluginManager:
        """OpenCode Python plugin and Agent Plugins 1.0 bundle manager."""
        raise NotImplementedError

    @property
    def router(self) -> ModelRouter:
        """Role-based and cross-family model selector."""
        raise NotImplementedError

    @property
    def reviewer(self) -> AdversarialReviewer:
        """Cross-model rubber_duck, diff, and security review council."""
        raise NotImplementedError

    @property
    def worktrees(self) -> WorktreeManager:
        """Isolated worker git worktree and changeset manager."""
        raise NotImplementedError

    @property
    def supervisor(self) -> AgentSupervisor:
        """Hierarchical sync/background subagent and /fleet DAG supervisor."""
        raise NotImplementedError

    @property
    def dreamer(self) -> DreamRunner:
        """Four-phase cross-session Dreaming consolidation engine."""
        raise NotImplementedError

    @property
    def dream_scheduler(self) -> DreamScheduler:
        """Lockfile-guarded idle auto-dream trigger."""
        raise NotImplementedError

    @property
    def ahp(self) -> AhpHostServer:
        """Agent Host Protocol WebSocket server for VS Code and multi-UI sync."""
        raise NotImplementedError

    @property
    def a2a_client(self) -> A2AClientBridge:
        """Outbound Agent2Agent discovery and delegation client."""
        raise NotImplementedError

    @property
    def a2a_server(self) -> A2AHostServer:
        """Inbound Agent2Agent server mesh endpoint."""
        raise NotImplementedError

    @property
    def panels(self) -> PanelCanvasServer:
        """Interactive diagram and selector-diff custom workflow panel server."""
        raise NotImplementedError

    @property
    def hot_reload(self) -> HotReloadWatcher:
        """Live plugin, skill, and panel file watcher."""
        raise NotImplementedError

    @property
    def evolver(self) -> SelfEvolver:
        """`/evolve` self-modification pipeline."""
        raise NotImplementedError

    @property
    def evaluator(self) -> EvalRunner:
        """`harness eval` benchmark and regression suite runner."""
        raise NotImplementedError

    async def start(self, *, start_network_listeners: bool = False) -> None:
        """Initialize stores, plugins, runtime, hot-reload, and optional AHP/A2A listeners."""
        raise NotImplementedError

    async def stop(self) -> None:
        """Flush session indices, evaluate idle auto-dream, and shut down subsystems."""
        raise NotImplementedError

    async def __aenter__(self) -> Self:
        raise NotImplementedError

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        raise NotImplementedError
