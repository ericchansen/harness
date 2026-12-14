"""Layer 2 cross-model rubber-duck, diff, and security review council contracts."""

from collections.abc import Sequence
from enum import StrEnum
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field

from harness.orchestration.router import ModelRouter
from harness.sdkadapter import CopilotRuntimeProtocol
from harness.types import FrozenModel


class ReviewSeverity(StrEnum):
    """Actionable severity level of a critic or code-review finding."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class DiffScope(StrEnum):
    """Git diff boundary inspected by code_review and security_review."""

    UNSTAGED = "unstaged"
    STAGED = "staged"
    BRANCH = "branch"


class PlanReviewTarget(FrozenModel):
    """Plan artifact and problem statement submitted to rubber_duck."""

    kind: Literal["plan"] = "plan"
    problem_statement: str
    plan_markdown: str
    workspace_dir: Path


class DiffReviewTarget(FrozenModel):
    """Working-tree or branch diff submitted to code_review or rubber_duck."""

    kind: Literal["diff"] = "diff"
    scope: DiffScope = DiffScope.BRANCH
    base_ref: str | None = None
    workspace_dir: Path


class ArchitectureReviewTarget(FrozenModel):
    """Module/interface paths submitted for structural architecture critique."""

    kind: Literal["architecture"] = "architecture"
    focus_question: str
    paths: tuple[Path, ...]
    workspace_dir: Path


type ReviewTarget = Annotated[
    PlanReviewTarget | DiffReviewTarget | ArchitectureReviewTarget,
    Field(discriminator="kind"),
]


class ReviewFinding(FrozenModel):
    """Single defect, logic flaw, or security risk identified by a critic model."""

    severity: ReviewSeverity
    confidence: float = Field(ge=0.0, le=1.0)
    file_path: Path | None = None
    start_line: int | None = None
    end_line: int | None = None
    title: str
    rationale: str
    suggested_fix: str | None = None
    reported_by_models: tuple[str, ...] = ()


class CouncilVerdict(FrozenModel):
    """Synthesized result from a single cross-family critic or multi-model council."""

    approved: bool
    models_consulted: tuple[str, ...]
    consensus_findings: tuple[ReviewFinding, ...] = ()
    disputed_findings: tuple[ReviewFinding, ...] = ()
    summary_markdown: str


class RubberDuckArgs(FrozenModel):
    """Agent-facing input schema for the rubber_duck critique tool."""

    focus: str
    target_kind: Literal["plan", "diff", "architecture"] = "plan"
    models: tuple[str, ...] = ()


class CodeReviewArgs(FrozenModel):
    """Agent-facing input schema for code_review and security_review tools."""

    scope: DiffScope = DiffScope.BRANCH
    base_ref: str | None = None
    security_only: bool = False
    models: tuple[str, ...] = ()


class AdversarialReviewer:
    """Runs isolated read-only cross-family critic sessions and multi-model councils."""

    def __init__(
        self,
        runtime: CopilotRuntimeProtocol,
        router: ModelRouter,
    ) -> None:
        raise NotImplementedError

    async def rubber_duck(
        self,
        target: ReviewTarget,
        *,
        primary_model_id: str,
        explicit_models: Sequence[str] | None = None,
    ) -> CouncilVerdict:
        """Critique a plan, diff, or design using a cross-family model or council."""
        raise NotImplementedError

    async def review_diff(
        self,
        target: DiffReviewTarget,
        *,
        primary_model_id: str,
        security_focus: bool = False,
        explicit_models: Sequence[str] | None = None,
    ) -> CouncilVerdict:
        """Run diff and caller-reachability review across one or more critic models."""
        raise NotImplementedError
