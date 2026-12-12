"""Layer 3 `/evolve` worktree self-modification, verification, and hot-reload pipeline."""

from enum import StrEnum
from pathlib import Path

from harness.config import HarnessConfig
from harness.orchestration.worktree import IsolatedWorktree, WorktreeManager
from harness.plugins.manager import HotReloadReport, PluginManager
from harness.review.critic import AdversarialReviewer, CouncilVerdict
from harness.sdkadapter import CopilotRuntimeProtocol
from harness.types import ChangesetId, CoordinatorToken, FrozenModel, SessionId


class EvolutionTargetKind(StrEnum):
    """Kind of self-modification requested via `/evolve` or Dream synthesis."""

    PYTHON_PLUGIN = "python_plugin"
    SKILL = "skill"
    AGENT_PERSONA = "agent_persona"
    PANEL = "panel"
    HARNESS_CORE = "harness_core"


class EvolutionRequest(FrozenModel):
    """User or Dream-generated specification for extending or modifying harness."""

    session_id: SessionId
    goal: str
    target_kind: EvolutionTargetKind = EvolutionTargetKind.PYTHON_PLUGIN
    auto_apply_if_verified: bool = False


class EvolutionProposal(FrozenModel):
    """Architectural proposal generated prior to applying self-modifying changes."""

    request: EvolutionRequest
    summary_markdown: str
    touched_paths: tuple[Path, ...]
    worktree: IsolatedWorktree


class EvolutionOutcome(FrozenModel):
    """Verified outcome of an `/evolve` run including critic verdict and hot-reload."""

    changeset_id: ChangesetId
    tests_passed: bool
    critic_verdict: CouncilVerdict
    applied: bool
    reload_report: HotReloadReport | None = None


class SelfEvolver:
    """Authors, tests, reviews, and hot-reloads harness extensions in isolated worktrees."""

    def __init__(
        self,
        runtime: CopilotRuntimeProtocol,
        worktrees: WorktreeManager,
        reviewer: AdversarialReviewer,
        plugins: PluginManager,
    ) -> None:
        raise NotImplementedError

    async def propose(
        self,
        request: EvolutionRequest,
        repo_root: Path,
    ) -> EvolutionProposal:
        """Provision a worktree and draft a reviewable self-modification proposal."""
        raise NotImplementedError

    async def implement_and_verify(
        self,
        proposal: EvolutionProposal,
        *,
        primary_model_id: str,
    ) -> EvolutionOutcome:
        """Implement the proposal in its worktree, run pytest, and run rubber_duck."""
        raise NotImplementedError

    async def promote_and_reload(
        self,
        token: CoordinatorToken,
        outcome: EvolutionOutcome,
        config: HarnessConfig,
        *,
        target_root: Path,
    ) -> HotReloadReport:
        """Merge verified changeset via CoordinatorToken and hot-reload into host."""
        raise NotImplementedError
