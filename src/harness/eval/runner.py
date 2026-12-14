"""Layer 3 `harness eval` trajectory and benchmark regression runner contracts."""

from datetime import datetime
from enum import StrEnum
from pathlib import Path

from pydantic import Field

from harness.config import HarnessConfig
from harness.review.critic import AdversarialReviewer
from harness.sdkadapter import CopilotRuntimeProtocol
from harness.types import EvalRunId, FrozenModel, TokenUsage


class EvalAssertionKind(StrEnum):
    """Assertion mechanism grading an evaluation task run."""

    EXIT_CODE_ZERO = "exit_code_zero"
    FILE_CONTAINS = "file_contains"
    DIFF_NON_EMPTY = "diff_non_empty"
    RUBRIC_MODEL = "rubric_model"


class EvalAssertionSpec(FrozenModel):
    """Single deterministic or cross-model grading check for an eval task."""

    kind: EvalAssertionKind
    command: str | None = None
    target_path: Path | None = None
    expected_substring: str | None = None
    rubric_prompt: str | None = None


class EvalCaseSpec(FrozenModel):
    """Single reproducible benchmark scenario inside an eval suite."""

    case_id: str
    description: str
    fixture_dir: Path
    prompt: str
    assertions: tuple[EvalAssertionSpec, ...]
    timeout_seconds: float = 300.0


class EvalSuiteSpec(FrozenModel):
    """Collection of benchmark scenarios loaded from YAML/JSON."""

    suite_name: str
    cases: tuple[EvalCaseSpec, ...]


class EvalCaseMetrics(FrozenModel):
    """Latency, token cost, and compaction statistics for one eval case."""

    wall_seconds: float
    turns: int
    compactions: int = 0
    usage: TokenUsage = Field(default_factory=TokenUsage)


class EvalCaseResult(FrozenModel):
    """Outcome and metrics for a single executed EvalCaseSpec."""

    case_id: str
    passed: bool
    failed_assertions: tuple[str, ...] = ()
    metrics: EvalCaseMetrics


class EvalSuiteReport(FrozenModel):
    """Aggregated scorecard for a full `harness eval` run."""

    run_id: EvalRunId
    suite_name: str
    label: str
    pass_rate: float
    results: tuple[EvalCaseResult, ...]
    completed_at: datetime


class EvalComparisonReport(FrozenModel):
    """Regression delta comparing a candidate harness configuration to a baseline."""

    baseline_run_id: EvalRunId
    candidate_run_id: EvalRunId
    pass_rate_delta: float
    regressions: tuple[str, ...] = ()
    improvements: tuple[str, ...] = ()
    token_delta: int = 0


class EvalRunner:
    """Executes benchmark suites in isolated worktrees to catch harness regressions."""

    def __init__(
        self,
        runtime: CopilotRuntimeProtocol,
        reviewer: AdversarialReviewer,
    ) -> None:
        raise NotImplementedError

    def load_suite(self, suite_path: Path) -> EvalSuiteSpec:
        """Parse and validate an EvalSuiteSpec from disk."""
        raise NotImplementedError

    async def run_case(
        self,
        case: EvalCaseSpec,
        config: HarnessConfig,
    ) -> EvalCaseResult:
        """Run one eval scenario inside a fresh temporary worktree copy."""
        raise NotImplementedError

    async def run_suite(
        self,
        suite: EvalSuiteSpec,
        config: HarnessConfig,
        *,
        label: str = "default",
    ) -> EvalSuiteReport:
        """Execute all cases in suite and persist the EvalSuiteReport."""
        raise NotImplementedError

    def compare(
        self,
        baseline: EvalSuiteReport,
        candidate: EvalSuiteReport,
    ) -> EvalComparisonReport:
        """Compute pass-rate, latency, and token deltas between two suite runs."""
        raise NotImplementedError
