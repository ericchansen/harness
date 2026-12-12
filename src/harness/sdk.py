"""Layer 3 embeddable Python SDK facade for building custom self-evolving dev tools."""

from pathlib import Path
from types import TracebackType
from typing import Self

from harness.config import HarnessConfig
from harness.host import HarnessHost
from harness.panels.canvas import PanelInstance, SelectorDiffOp
from harness.review.critic import CouncilVerdict, DiffScope
from harness.sessions.manager import ManagedSession
from harness.types import (
    CheckpointId,
    ExecutionMode,
    SessionId,
    SteerMode,
    TurnId,
)


class HarnessSession:
    """Ergonomic high-level handle for driving a single session from custom Python tools."""

    def __init__(self, host: HarnessHost, info: ManagedSession) -> None:
        raise NotImplementedError

    @property
    def session_id(self) -> SessionId:
        """Unique session identifier."""
        raise NotImplementedError

    async def ask(self, prompt: str) -> str:
        """Send a prompt and await the assistant's final markdown reply."""
        raise NotImplementedError

    async def steer(self, message: str, *, mode: SteerMode = SteerMode.IMMEDIATE) -> TurnId:
        """Inject immediate mid-turn steering or queue the next user message."""
        raise NotImplementedError

    async def set_mode(self, mode: ExecutionMode) -> None:
        """Switch session between plan, interactive, and autopilot modes."""
        raise NotImplementedError

    async def rubber_duck(self, focus: str) -> CouncilVerdict:
        """Run a cross-family adversarial critique on the session's current plan or diff."""
        raise NotImplementedError

    async def review_diff(self, *, scope: DiffScope = DiffScope.BRANCH) -> CouncilVerdict:
        """Run a cross-family diff review over the session's workspace."""
        raise NotImplementedError

    async def undo(self, checkpoint_id: CheckpointId | None = None) -> None:
        """Rewind working-tree edits to the previous or specified shadow checkpoint."""
        raise NotImplementedError

    async def open_panel(self, title: str, initial_html: str) -> PanelInstance:
        """Open a live selector-diff workflow panel bound to this session."""
        raise NotImplementedError

    async def update_panel(
        self,
        panel: PanelInstance,
        diffs: tuple[SelectorDiffOp, ...],
    ) -> PanelInstance:
        """Apply minimal deterministic selector diffs to an open panel."""
        raise NotImplementedError


class HarnessClient:
    """Async context-managed client embedding HarnessHost inside custom Python apps."""

    def __init__(
        self,
        config: HarnessConfig | None = None,
        *,
        workspace_dir: Path | None = None,
        expose_ahp: bool = False,
    ) -> None:
        raise NotImplementedError

    @property
    def host(self) -> HarnessHost:
        """Underlying HarnessHost instance."""
        raise NotImplementedError

    async def create_session(
        self,
        *,
        working_directory: Path | None = None,
        model_id: str = "auto",
        mode: ExecutionMode = ExecutionMode.INTERACTIVE,
    ) -> HarnessSession:
        """Create and return a ready-to-use HarnessSession."""
        raise NotImplementedError

    async def resume_session(self, session_id: SessionId) -> HarnessSession:
        """Resume an existing persisted session by ID."""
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
