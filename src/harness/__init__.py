"""Self-evolving coding agent harness built on github-copilot-sdk."""

from harness.config import HarnessConfig, load_layered_config
from harness.host import HarnessHost
from harness.sdk import HarnessClient, HarnessSession

__version__ = "0.1.0"

__all__ = [
    "HarnessClient",
    "HarnessConfig",
    "HarnessHost",
    "HarnessSession",
    "__version__",
    "load_layered_config",
]
