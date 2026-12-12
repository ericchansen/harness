"""Layer 2 role-based ModelRouter with automatic cross-family critic selection."""

from collections.abc import Set as AbstractSet

from harness.config import ModelRoutingSettings
from harness.sdkadapter import CopilotRuntimeProtocol, ModelDescriptor
from harness.types import FrozenModel, ModelFamily, ModelRole, ReasoningEffort


class ResolvedModelRoute(FrozenModel):
    """Concrete model, vendor family, and reasoning effort chosen for a task."""

    role: ModelRole
    model_id: str
    family: ModelFamily
    reasoning_effort: ReasoningEffort | None = None
    provider_name: str | None = None
    is_utility: bool = False


class ModelRouter:
    """Resolves cognitive roles against live Copilot + BYOK model catalogs."""

    def __init__(
        self,
        runtime: CopilotRuntimeProtocol,
        settings: ModelRoutingSettings,
    ) -> None:
        raise NotImplementedError

    async def refresh_catalog(self) -> list[ModelDescriptor]:
        """Fetch and cache live normal and utility models from CopilotRuntimeProtocol."""
        raise NotImplementedError

    def infer_family(self, model_id: str) -> ModelFamily:
        """Classify a model identifier into its underlying vendor family."""
        raise NotImplementedError

    async def select_for_role(
        self,
        role: ModelRole,
        *,
        primary_model_id: str | None = None,
        exclude_families: AbstractSet[ModelFamily] = frozenset(),
    ) -> ResolvedModelRoute:
        """Resolve the optimal model for role, honoring cross-family constraints."""
        raise NotImplementedError

    async def select_cross_family_council(
        self,
        primary_model_id: str,
        *,
        count: int = 2,
    ) -> list[ResolvedModelRoute]:
        """Select distinct non-primary model families for parallel adversarial review."""
        raise NotImplementedError
