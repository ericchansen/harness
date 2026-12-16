# AGENTS.md

## Overview

`harness` is a self-evolving Python 3.12+ coding agent harness built on [`github-copilot-sdk`](https://github.com/microsoft/copilot-sdk), [`mem0ai`](https://github.com/mem0ai/mem0), [`pydantic-settings`](https://docs.pydantic.dev/latest/concepts/pydantic_settings/#cli-support), [`mcp`](https://github.com/modelcontextprotocol/python-sdk), and [`a2a-sdk`](https://a2a-protocol.org/v0.2.0/sdk/python/).

Phase 1 defines the strictly-typed architectural skeleton: every domain model, `Protocol`, capability token, and async/sync signature is typed and verified under `basedpyright` (`strict` mode) and `ruff`, with runtime bodies stubbed as `...` or `raise NotImplementedError`.

## Four-Layer Acyclic Module Architecture

All imports in `src/harness/` must flow strictly downward (`Layer 3 -> Layer 2 -> Layer 1 -> Layer 0`). `tests/testcontracts.py` enforces these rules automatically:

| Layer | Modules | Responsibility & Constraints |
| --- | --- | --- |
| **Layer 0** | `types.py`, `config.py` | Pure `NewType` IDs, `CoordinatorToken`, enums, immutable Pydantic value models, and layered `HarnessConfig(BaseSettings)`. `types.py` imports zero `harness.*` modules. |
| **Layer 1** | `sdkadapter.py`, `guards/`, `sessions/`, `memory/` | Isolates `copilot.*` strictly inside `sdkadapter.py` and `mem0.*` inside `memory/backends.py`. Defines `SessionManager`, `CrossSessionIndex` ([SQLite FTS5](https://www.sqlite.org/fts5.html) + structured views), optimistic `(mtime_ns, sha256)` `FileEditGuard`, `ShellExecutionGuard`, shadow-index `ShadowCheckpointStore`, and secret-guarded `MemoryStore` over `MemoryBackendProtocol` ([Mem0](https://github.com/mem0ai/mem0) `Mem0MemoryBackend`). |
| **Layer 2** | `plugins/`, `orchestration/`, `review/`, `dreaming/` | Defines `HookBus`, [OpenCode-style](https://open-code.ai/en/docs/plugins) `HarnessPlugin` + [Agent Plugins 1.0](https://docs.github.com/copilot/concepts/agents/copilot-cli/about-cli-plugins) `PluginManager`, cross-family `ModelRouter`, `AdversarialReviewer` councils, `CoordinatorToken`-gated `WorktreeManager`, `AgentSupervisor`, and 4-phase [Dreaming](https://www.anthropic.com/research/components-of-agent-memory) `DreamRunner`. |
| **Layer 3** | `ahp/`, `a2a/`, `panels/`, `evolution/`, `eval/`, `host.py`, `sdk.py`, `ui/`, `cli.py` | Composes `HarnessHost`, embeddable `HarnessClient` SDK, [AHP](https://microsoft.github.io/agent-host-protocol/specification/overview.html) WebSocket host, [A2A](https://a2a-protocol.org/latest/specification/) client/server mesh, selector-diff `PanelCanvasServer`, `/evolve` + hot-reload, `EvalRunner`, TUI, and `CliApp` subcommands. |

## Core Architectural Invariants

1. **Single SDK Boundary (`sdkadapter.py`)**: Never import `copilot` outside `src/harness/sdkadapter.py`. Internal subsystems depend on `CopilotRuntimeProtocol` and `CopilotSessionProtocol`.
2. **Underscore-Free Module & Package Names**: All Python module filenames and package directory namespaces in `src/` and `tests/` use lowercase alphanumeric characters without underscores (`^[a-z][a-z0-9]*$`, excluding Python's reserved `__init__.py` / `__main__.py`), enforced by `tests/testcontracts.py`.
3. **Type-Level Merge Governance (`CoordinatorToken`)**: `WorktreeManager.merge_changeset` requires an unforgeable `CoordinatorToken` held only by the parent `HarnessHost`, preventing sibling worker subagents from force-merging unfinished peer worktrees.
4. **Optimistic File Concurrency (`FileStamp`)**: `FileEditGuard` tracks `(mtime_ns, sha256, size_bytes)` per viewed path and returns `StaleEditConflict` if an external editor modifies a file before `edit`/`create`/`apply_patch`.
5. **Cross-Family Critique by Default**: `ModelRoutingSettings` sets `cross_family_from_primary=True` on both `critic` (`rubber_duck`) and `reviewer` (`code_review` / `security_review`).
6. **Strict Static Typing**: Every function and method parameter and return value must carry explicit type annotations (`ruff` `ANN` + `basedpyright` `strict`). Avoid `Any` at module boundaries; use `JsonValue` / `JsonObject` / `SqlScalar` or explicit Pydantic models.

## Validation Commands

```powershell
uv sync
uv run ruff check
uv run basedpyright
uv run pytest
uv run harness --help
```
