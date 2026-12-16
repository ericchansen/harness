"""Architectural contract tests enforcing layer boundaries, SDK isolation, and CLI schemas."""

import ast
import importlib
import inspect
import pkgutil
import re
from pathlib import Path

import pytest

import harness
from harness.a2a.client import A2AClientBridge
from harness.cli import main as cli_main
from harness.config import HarnessConfig
from harness.memory.backends import Mem0MemoryBackend, MemoryBackendProtocol
from harness.orchestration.supervisor import RemoteAgentBackendProtocol, SubagentSpawnSpec
from harness.orchestration.worktree import WorktreeManager
from harness.sdkadapter import (
    CopilotRuntimeProtocol,
    CopilotSdkRuntimeAdapter,
    CopilotSdkSessionAdapter,
    CopilotSessionProtocol,
)
from harness.types import CoordinatorToken

SRC_ROOT = Path(harness.__file__).resolve().parent
REPO_ROOT = SRC_ROOT.parent.parent
MODULE_NAME_RE = re.compile(r"^[a-z][a-z0-9]*$")

LAYER_BY_PREFIX: dict[str, int] = {
    "harness.types": 0,
    "harness.config": 0,
    "harness.sdkadapter": 1,
    "harness.guards": 1,
    "harness.sessions": 1,
    "harness.memory": 1,
    "harness.plugins": 2,
    "harness.orchestration": 2,
    "harness.review": 2,
    "harness.dreaming": 2,
    "harness.ahp": 3,
    "harness.a2a": 3,
    "harness.panels": 3,
    "harness.evolution": 3,
    "harness.eval": 3,
    "harness.host": 3,
    "harness.sdk": 3,
    "harness.ui": 3,
    "harness.cli": 3,
    "harness": 3,
}


def _layer_for_module(module_name: str) -> int:
    for prefix, layer in sorted(LAYER_BY_PREFIX.items(), key=lambda kv: -len(kv[0])):
        if module_name == prefix or module_name.startswith(f"{prefix}."):
            return layer
    raise AssertionError(f"Unclassified module in layer map: {module_name}")


def _iter_harness_modules() -> list[tuple[str, Path]]:
    modules: list[tuple[str, Path]] = [("harness", SRC_ROOT / "__init__.py")]
    for info in pkgutil.walk_packages([str(SRC_ROOT)], prefix="harness."):
        rel_parts = info.name.split(".")[1:]
        candidate = SRC_ROOT.joinpath(*rel_parts)
        py_file = candidate.with_suffix(".py")
        pkg_init = candidate / "__init__.py"
        modules.append((info.name, py_file if py_file.exists() else pkg_init))
    return modules


def test_four_layer_acyclic_imports_and_copilot_sdk_isolation() -> None:
    violations: list[str] = []
    for mod_name, file_path in _iter_harness_modules():
        src_layer = _layer_for_module(mod_name)
        tree = ast.parse(file_path.read_text(encoding="utf-8"), filename=str(file_path))

        for node in ast.walk(tree):
            if not isinstance(node, ast.Import | ast.ImportFrom):
                continue
            imported: list[str] = []
            if isinstance(node, ast.Import):
                imported.extend(alias.name for alias in node.names)
            elif node.module:
                if node.level == 0:
                    imported.append(node.module)
                else:
                    violations.append(f"{mod_name}:{node.lineno} uses relative import")

            for target in imported:
                if (
                    target == "copilot" or target.startswith("copilot.")
                ) and mod_name != "harness.sdkadapter":
                    violations.append(
                        f"{mod_name}:{node.lineno} imports '{target}' outside sdkadapter.py"
                    )
                if (
                    target == "mem0" or target.startswith("mem0.")
                ) and mod_name != "harness.memory.backends":
                    violations.append(
                        f"{mod_name}:{node.lineno} imports '{target}' outside memory/backends.py"
                    )
                if mod_name == "harness.types" and target.startswith("harness"):
                    violations.append(
                        f"harness.types:{node.lineno} must have zero internal imports ({target})"
                    )
                if target.startswith("harness") and mod_name != "harness":
                    dst_layer = _layer_for_module(target)
                    if dst_layer > src_layer:
                        violations.append(
                            f"{mod_name} (L{src_layer}):{node.lineno} -> "
                            f"{target} (L{dst_layer}) violates downward layer dependency"
                        )

    assert not violations, "Architecture violations:\n" + "\n".join(violations)


def test_all_modules_import_cleanly_and_expose_full_type_annotations() -> None:
    missing_annotations: list[str] = []
    for mod_name, _ in _iter_harness_modules():
        mod = importlib.import_module(mod_name)
        for attr_name, obj in vars(mod).items():
            if inspect.isfunction(obj) and obj.__module__ == mod_name:
                sig = inspect.signature(obj)
                if sig.return_annotation is inspect.Signature.empty:
                    missing_annotations.append(f"{mod_name}.{attr_name} missing return annotation")
                for p in sig.parameters.values():
                    if p.name != "self" and p.annotation is inspect.Signature.empty:
                        missing_annotations.append(
                            f"{mod_name}.{attr_name}({p.name}) missing annotation"
                        )
            elif inspect.isclass(obj) and obj.__module__ == mod_name:
                for m_name, member in obj.__dict__.items():
                    fn: object = getattr(member, "__func__", member)
                    if (
                        inspect.isfunction(fn)
                        and fn.__module__ == mod_name
                        and m_name != "__subclasshook__"
                    ):
                        sig = inspect.signature(fn)
                        if sig.return_annotation is inspect.Signature.empty:
                            missing_annotations.append(
                                f"{mod_name}.{attr_name}.{m_name} missing return annotation"
                            )
                        for p in sig.parameters.values():
                            if p.name not in {"self", "cls"} and (
                                p.annotation is inspect.Signature.empty
                            ):
                                missing_annotations.append(
                                    f"{mod_name}.{attr_name}.{m_name}({p.name}) missing annotation"
                                )

    assert not missing_annotations, "\n".join(missing_annotations)


@pytest.mark.parametrize(
    ("protocol_cls", "impl_cls"),
    [
        (CopilotRuntimeProtocol, CopilotSdkRuntimeAdapter),
        (CopilotSessionProtocol, CopilotSdkSessionAdapter),
        (MemoryBackendProtocol, Mem0MemoryBackend),
        (RemoteAgentBackendProtocol, A2AClientBridge),
    ],
)
def test_protocol_implementations_match_protocol_members(
    protocol_cls: type,
    impl_cls: type,
) -> None:
    proto_members = {
        k
        for k, v in protocol_cls.__dict__.items()
        if not k.startswith("_") and (callable(v) or isinstance(v, property))
    }
    for name in proto_members:
        assert hasattr(impl_cls, name), (
            f"{impl_cls.__name__} missing {protocol_cls.__name__}.{name}"
        )
        proto_attr = getattr(protocol_cls, name)
        impl_attr = getattr(impl_cls, name)
        if inspect.isfunction(proto_attr) and inspect.isfunction(impl_attr):
            proto_params = list(inspect.signature(proto_attr).parameters.values())[1:]
            impl_params = list(inspect.signature(impl_attr).parameters.values())[1:]
            assert [p.name for p in proto_params] == [p.name for p in impl_params], (
                f"Parameter mismatch on {impl_cls.__name__}.{name}"
            )


def test_coordinator_token_gates_worktree_changeset_merges() -> None:
    merge_sig = inspect.signature(WorktreeManager.merge_changeset)
    params = list(merge_sig.parameters.values())
    assert params[1].name == "token"
    assert params[1].annotation is CoordinatorToken
    assert "token" not in SubagentSpawnSpec.model_fields


@pytest.mark.parametrize(
    "cli_args",
    [
        ["--help"],
        ["chat", "--help"],
        ["sessions", "--help"],
        ["models", "--help"],
        ["plugins", "--help"],
        ["mcp", "--help"],
        ["serve", "--help"],
        ["review", "--help"],
        ["memory", "--help"],
        ["dream", "--help"],
        ["evolve", "--help"],
        ["eval", "--help"],
    ],
)
def test_pydantic_settings_cli_help_renders_all_subcommands(cli_args: list[str]) -> None:
    with pytest.raises(SystemExit) as exc_info:
        cli_main(cli_args)
    assert exc_info.value.code == 0


def test_python_module_and_package_names_contain_no_underscores() -> None:
    invalid: list[str] = []
    for root in (REPO_ROOT / "src", REPO_ROOT / "tests"):
        for path in root.rglob("*"):
            if "__pycache__" in path.parts or path.name.startswith("."):
                continue
            bad_dir = path.is_dir() and path != root and not MODULE_NAME_RE.match(path.name)
            bad_file = (
                path.suffix == ".py"
                and path.name not in {"__init__.py", "__main__.py"}
                and not MODULE_NAME_RE.match(path.stem)
            )
            if bad_dir or bad_file:
                invalid.append(str(path.relative_to(REPO_ROOT)))

    assert not invalid, "Underscore or non-standard module/package names:\n" + "\n".join(invalid)


def test_default_harness_config_and_json_schema_roundtrip() -> None:
    cfg = HarnessConfig()
    assert cfg.routing.critic.cross_family_from_primary is True
    assert cfg.routing.reviewer.cross_family_from_primary is True
    assert cfg.memory.disable_telemetry is True
    assert cfg.memory.reject_secrets is True
    schema = HarnessConfig.model_json_schema()
    assert "compaction" in schema["properties"]
    assert "memory" in schema["properties"]
    assert "dream" in schema["properties"]
