"""Layer 3 live plugin, skill, agent, and panel file watcher for hot-reloading."""

from collections.abc import Sequence
from datetime import datetime
from enum import StrEnum
from pathlib import Path

from harness.config import HarnessConfig
from harness.plugins.manager import HotReloadReport, PluginManager
from harness.types import FrozenModel


class WatchedArtifactKind(StrEnum):
    """Filesystem artifact category monitored for mid-session hot-reload."""

    PYTHON_PLUGIN = "python_plugin"
    BUNDLE_MANIFEST = "bundle_manifest"
    SKILL_MD = "skill_md"
    AGENT_MD = "agent_md"
    PANEL_TEMPLATE = "panel_template"


class FileChangeRecord(FrozenModel):
    """Detected creation, modification, or deletion inside watched customization dirs."""

    path: Path
    kind: WatchedArtifactKind
    change: str
    detected_at: datetime


class HotReloadWatcher:
    """Watches plugin, skill, and panel directories and triggers atomic reloads."""

    def __init__(
        self,
        plugin_manager: PluginManager,
        watched_roots: Sequence[Path],
        *,
        debounce_ms: int = 250,
    ) -> None:
        raise NotImplementedError

    async def start(self, config: HarnessConfig) -> None:
        """Start background filesystem polling/notification loop."""
        raise NotImplementedError

    async def stop(self) -> None:
        """Stop background watcher cleanly."""
        raise NotImplementedError

    async def poll_once(self, config: HarnessConfig) -> HotReloadReport | None:
        """Scan watched roots once and trigger PluginManager.hot_reload if dirty."""
        raise NotImplementedError
