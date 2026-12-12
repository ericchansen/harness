"""Layer 3 interactive PR architecture diagrams and selector-diff workflow panels."""

from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field

from harness.types import FrozenModel, JsonObject, PanelId, SessionId


class ReplaceSelectorOp(FrozenModel):
    """Replace inner/outer HTML of an element addressed by `data-panel-id` selector."""

    op: Literal["replace"] = "replace"
    selector: str
    html: str


class AppendSelectorOp(FrozenModel):
    """Append child HTML inside a container addressed by `data-panel-id` selector."""

    op: Literal["append"] = "append"
    selector: str
    html: str


class RemoveSelectorOp(FrozenModel):
    """Remove an element addressed by `data-panel-id` selector."""

    op: Literal["remove"] = "remove"
    selector: str


class SetAttributeOp(FrozenModel):
    """Mutate an attribute (e.g. class or status badge) on a `data-panel-id` element."""

    op: Literal["set_attr"] = "set_attr"
    selector: str
    attribute: str
    value: str


type SelectorDiffOp = Annotated[
    ReplaceSelectorOp | AppendSelectorOp | RemoveSelectorOp | SetAttributeOp,
    Field(discriminator="op"),
]


class PanelClientEvent(FrozenModel):
    """User click, input, or checklist toggle captured in a panel and sent to session."""

    panel_id: PanelId
    session_id: SessionId
    event_type: Literal["click", "change", "submit", "select_node"]
    target_element_id: str
    payload: JsonObject = Field(default_factory=dict)


class PanelTemplate(FrozenModel):
    """Saved custom workflow panel persisted under `~/.harness/panels/`."""

    name: str
    title: str
    kind: Literal["architecture_diagram", "review_checklist", "custom_html"]
    initial_html: str
    saved_at: datetime
    path: Path


class PanelInstance(FrozenModel):
    """Running WebSocket-synced canvas panel bound to an active session."""

    panel_id: PanelId
    session_id: SessionId
    title: str
    kind: Literal["architecture_diagram", "review_checklist", "custom_html"]
    url: str
    revision: int = 1


class PanelCanvasServer:
    """Serves interactive architecture diagrams and saveable selector-diff UI panels."""

    def __init__(self, templates_dir: Path) -> None:
        raise NotImplementedError

    async def open_panel(
        self,
        session_id: SessionId,
        *,
        title: str,
        kind: Literal["architecture_diagram", "review_checklist", "custom_html"],
        initial_html: str,
    ) -> PanelInstance:
        """Create and serve a live WebSocket panel for a session."""
        raise NotImplementedError

    async def apply_diffs(
        self,
        panel_id: PanelId,
        ops: Sequence[SelectorDiffOp],
    ) -> PanelInstance:
        """Deterministically apply minimal HTML selector diffs and broadcast to clients."""
        raise NotImplementedError

    async def handle_client_event(self, event: PanelClientEvent) -> None:
        """Forward user DOM interactions from the panel back into the owning session."""
        raise NotImplementedError

    async def save_template(self, panel_id: PanelId, name: str) -> PanelTemplate:
        """Persist a working dynamic panel to `~/.harness/panels/<name>` for reuse."""
        raise NotImplementedError

    def list_saved_templates(self) -> list[PanelTemplate]:
        """List all saved personal workflow panel templates."""
        raise NotImplementedError
