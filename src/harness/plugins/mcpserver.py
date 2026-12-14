"""Layer 2 FastMCP server contract exposing harness tools to external MCP clients."""

from harness.memory.store import MemoryStore
from harness.sessions.index import CrossSessionIndex
from harness.types import FrozenModel


class HarnessMcpServerSpec(FrozenModel):
    """Configuration for `harness mcp serve` over stdio or Streamable HTTP."""

    server_name: str = "harness"
    expose_memory_tools: bool = True
    expose_session_search: bool = True
    expose_rubber_duck: bool = True


class HarnessMcpServer:
    """Exposes harness memory, cross-session search, and critique via official FastMCP."""

    def __init__(
        self,
        spec: HarnessMcpServerSpec,
        memory: MemoryStore,
        session_index: CrossSessionIndex,
    ) -> None:
        raise NotImplementedError

    async def serve_stdio(self) -> None:
        """Run the FastMCP server over stdin/stdout JSON-RPC."""
        raise NotImplementedError

    async def serve_http(self, host: str = "127.0.0.1", port: int = 8766) -> None:
        """Run the FastMCP server over Streamable HTTP."""
        raise NotImplementedError

    async def stop(self) -> None:
        """Gracefully close active MCP server transports."""
        raise NotImplementedError
