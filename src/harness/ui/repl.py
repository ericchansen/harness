"""Layer 3 prompt-toolkit + rich terminal REPL/TUI client contracts."""

from harness.host import HarnessHost
from harness.types import (
    ExecutionMode,
    FrozenModel,
    SessionId,
    TokenUsage,
    UserInputAnswerSet,
    UserInputRequestSpec,
)


class ReplStatusBarState(FrozenModel):
    """Live telemetry rendered in the bottom TUI status bar."""

    session_id: SessionId
    mode: ExecutionMode
    model_id: str
    active_subagents: int = 0
    active_shells: int = 0
    ahp_clients: int = 0
    compacting_in_background: bool = False
    usage: TokenUsage


class ReplClient:
    """Interactive terminal client attaching to HarnessHost."""

    def __init__(self, host: HarnessHost) -> None:
        raise NotImplementedError

    async def run_interactive(
        self,
        *,
        resume_session_id: SessionId | None = None,
        initial_mode: ExecutionMode | None = None,
        model_id: str | None = None,
    ) -> int:
        """Run the interactive prompt-toolkit loop with Shift+Tab mode cycling."""
        raise NotImplementedError

    async def run_oneshot(
        self,
        prompt: str,
        *,
        mode: ExecutionMode = ExecutionMode.AUTOPILOT,
        model_id: str | None = None,
    ) -> int:
        """Execute a single headless prompt, stream output, and return an exit code."""
        raise NotImplementedError

    async def cycle_mode(self, session_id: SessionId) -> ExecutionMode:
        """Advance session mode across interactive -> plan -> autopilot."""
        raise NotImplementedError

    async def dispatch_slash_command(
        self,
        session_id: SessionId,
        raw_command: str,
    ) -> bool:
        """Execute built-in (/plan, /duck, /review, /fleet, /dream, /evolve) or plugin command."""
        raise NotImplementedError

    async def render_user_input_form(
        self,
        request: UserInputRequestSpec,
    ) -> UserInputAnswerSet:
        """Render a structured ask_user or MCP elicitation schema in the terminal."""
        raise NotImplementedError
