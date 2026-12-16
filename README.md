# harness

Self-evolving Python 3.12+ coding agent harness built on [`github-copilot-sdk`](https://github.com/microsoft/copilot-sdk), [`mem0ai`](https://github.com/mem0ai/mem0), [`pydantic-settings`](https://docs.pydantic.dev/latest/concepts/pydantic_settings/#cli-support), [`mcp`](https://github.com/modelcontextprotocol/python-sdk), and [`a2a-sdk`](https://a2a-protocol.org/v0.2.0/sdk/python/).

> **Current Status — Phase 1 (Typed Architecture Skeleton)**: All 4 architectural layers, Pydantic v2 data contracts, `Protocol` interfaces, capability tokens, and CLI subcommands are defined and verified under `basedpyright` (`strict` mode) and `ruff`, with runtime bodies intentionally stubbed (`raise NotImplementedError`) so interfaces can be reviewed and iterated before implementation.

## Architecture Highlights

- **Copilot Rust Runtime Substrate (`sdkadapter.py`, `sessions/`)**: Isolates [`github-copilot-sdk`](https://github.com/microsoft/copilot-sdk/blob/main/python/README.md) behind `CopilotRuntimeProtocol` and `CopilotSessionProtocol`, leveraging native Infinite Sessions background compaction (`0.80` soft / `0.95` hard thresholds), built-in Rust file/ripgrep/LSP/shell tools, `rpc.mode` (`plan`, `interactive`, `autopilot`), `rpc.plan`, and `SteerMode.IMMEDIATE` mid-turn steering.
- **Cross-Session Search (`sessions/index.py`)**: Incremental SQLite WAL + [FTS5](https://www.sqlite.org/fts5.html) store (`~/.harness/session_index.db`) indexing `sessions`, `turns`, `checkpoints`, `session_files`, `session_refs` (commits/PRs/issues), and `tool_executions` for `session_search` and `session_store_sql`.
- **Workspace Guards & Shadow Checkpoints (`guards/`)**: Read-time `(mtime_ns, sha256)` optimistic file locking against concurrent human+agent edits, `plan`-mode write blocks, `shell.env` injection, and shadow `GIT_INDEX_FILE` snapshots (`/undo`, `/rewind`, `/fork`).
- **Dual-Ecosystem Plugins & Hot-Reload (`plugins/`, `evolution/`)**: Combines [GitHub Copilot Agent Plugins 1.0](https://docs.github.com/copilot/concepts/agents/copilot-cli/about-cli-plugins) bundles (`plugin.json`, `SKILL.md`, `.agent.md`, `commands/*.md`, `hooks.json`, `.mcp.json`, `lsp.json`) with [OpenCode-style](https://open-code.ai/en/docs/plugins) programmable Python `HarnessPlugin` modules, wildcard `-id` filtering, live hot-reload, and `/evolve` worktree self-modification.
- **Cross-Model Councils & Anti-Hostility Fleets (`orchestration/`, `review/`)**: `ModelRouter` defaults `rubber_duck` and `code_review` to a different model family than `primary` (plus multi-model councils); `WorktreeManager.merge_changeset` requires an unforgeable `CoordinatorToken` so sibling workers cannot force-merge peer branches.
- **Open-Source Agent Memory & Dreaming (`memory/`, `dreaming/`)**: Secret-guarded `MemoryStore` and `MemoryBackendProtocol` backed by embedded local [Mem0 (`mem0ai`)](https://github.com/mem0ai/mem0) ([local Qdrant](https://github.com/qdrant/qdrant-client) hybrid vector + BM25 + entity search and SQLite mutation history, with `MEM0_TELEMETRY=false` by default), pre-compaction memory flush, and 4-phase [Dreaming](https://www.anthropic.com/research/components-of-agent-memory) consolidation ([Claude Dreams pattern](https://platform.claude.com/docs/en/managed-agents/dreams)) with live codebase citation verification, skill synthesis, `--undo` snapshots, and lockfile-guarded idle auto-dreaming.
- **Distributed UI & Multi-Agent Mesh (`ahp/`, `a2a/`, `panels/`, `eval/`)**: [Agent Host Protocol (AHP)](https://microsoft.github.io/agent-host-protocol/specification/overview.html) WebSocket host for two-way live sync with VS Code (`remoteAgentHosts`, `Ctrl+Shift+A`) and client-tunneled tools, [A2A Protocol](https://a2a-protocol.org/latest/specification/) client/server mesh, saveable selector-diff workflow panels, embeddable `HarnessClient` SDK, and `harness eval` regression benchmarking.

## CLI Surface (`pydantic-settings` `CliApp`)

```text
harness chat [PROMPT] [--resume ID] [--mode plan|interactive|autopilot] [--model ID]
harness sessions [QUERY] [--repo OWNER/REPO] [--file PATH] [--sql QUERY] [--sync]
harness models [--include-utility]
harness plugins [--action list|check|reload]
harness mcp [--action list|serve-stdio|serve-http]
harness serve [--host 127.0.0.1] [--port 8765] [--enable-a2a]
harness review [--scope unstaged|staged|branch] [--security] [--models ...]
harness memory [--action status|search|list|get|history|delete] [--target QUERY_OR_ID]
harness dream [--scope user|project] [--steer TEXT] [--dry-run] [--undo]
harness evolve GOAL [--kind python_plugin|skill|agent_persona|panel|harness_core]
harness eval SUITE [--label NAME] [--compare-to BASELINE.json]
```

## Development Checks

```powershell
uv sync
uv run ruff check
uv run basedpyright
uv run pytest
```
