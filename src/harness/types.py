"""Layer 0 pure domain identifiers, enums, capability tokens, and value models."""

from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import Annotated, Literal, NewType

from pydantic import BaseModel, ConfigDict, Field

SessionId = NewType("SessionId", str)
TurnId = NewType("TurnId", str)
ToolCallId = NewType("ToolCallId", str)
AgentId = NewType("AgentId", str)
CheckpointId = NewType("CheckpointId", str)
ChangesetId = NewType("ChangesetId", str)
MemoryId = NewType("MemoryId", str)
DreamId = NewType("DreamId", str)
PanelId = NewType("PanelId", str)
PluginId = NewType("PluginId", str)
EvalRunId = NewType("EvalRunId", str)
RequestId = NewType("RequestId", str)

type JsonScalar = str | int | float | bool | None
type JsonValue = JsonScalar | list[JsonValue] | dict[str, JsonValue]
type JsonObject = dict[str, JsonValue]
type SqlScalar = str | int | float | bytes | None


class _CoordinatorSeal:
    """Private module seal preventing unprivileged construction of CoordinatorToken."""


class CoordinatorToken:
    """Unforgeable capability token held solely by the parent HarnessHost coordinator.

    Required by WorktreeManager.merge_changeset so sibling worker subagents can
    never force-merge unfinished peer branches.
    """

    __slots__ = ("_seal", "owner_session_id")

    def __init__(self, owner_session_id: SessionId, seal: _CoordinatorSeal) -> None:
        raise NotImplementedError


def mint_coordinator_token(owner_session_id: SessionId) -> CoordinatorToken:
    """Mint a CoordinatorToken for a root or parent coordinator session."""
    raise NotImplementedError


class ExecutionMode(StrEnum):
    """Enforced session operating mode."""

    PLAN = "plan"
    INTERACTIVE = "interactive"
    AUTOPILOT = "autopilot"


class SteerMode(StrEnum):
    """Delivery semantics when sending a message to an active session."""

    IMMEDIATE = "immediate"
    QUEUED = "queued"


class ModelRole(StrEnum):
    """Cognitive role resolved by ModelRouter."""

    PRIMARY = "primary"
    EXPLORE = "explore"
    CRITIC = "critic"
    REVIEWER = "reviewer"
    COMPACTOR = "compactor"
    DREAMER = "dreamer"


class ModelFamily(StrEnum):
    """Model vendor family used to enforce cross-family adversarial critique."""

    ANTHROPIC = "anthropic"
    OPENAI = "openai"
    GOOGLE = "google"
    XAI = "xai"
    MICROSOFT = "microsoft"
    OTHER = "other"


class ReasoningEffort(StrEnum):
    """Model reasoning budget tier."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    XHIGH = "xhigh"
    MAX = "max"


class MemoryScope(StrEnum):
    """Entity scope mapped onto Mem0 user_id, agent_id (project), and run_id (session)."""

    USER = "user"
    PROJECT = "project"
    SESSION = "session"


class PermissionAction(StrEnum):
    """Policy decision returned by guards and permission hooks."""

    ALLOW_ONCE = "allow_once"
    ALLOW_SESSION = "allow_session"
    DENY = "deny"
    ASK = "ask"


class AgentRunStatus(StrEnum):
    """Lifecycle status of a local subagent or remote A2A task."""

    RUNNING = "running"
    IDLE = "idle"
    AWAITING_INPUT = "awaiting_input"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class IsolationMode(StrEnum):
    """Workspace isolation strategy for spawned subagents."""

    SHARED = "shared"
    WORKTREE = "worktree"


class FrozenModel(BaseModel):
    """Base immutable value object disallowing undeclared fields."""

    model_config = ConfigDict(frozen=True, extra="forbid")


class FileStamp(FrozenModel):
    """Read-time fingerprint recorded by view for optimistic edit locking."""

    path: Path
    mtime_ns: int
    sha256: str
    size_bytes: int


class StaleEditConflict(FrozenModel):
    """Conflict raised when a file changed externally after the agent last viewed it."""

    path: Path
    expected: FileStamp
    actual: FileStamp
    external_diff: str


class GuardDecision(FrozenModel):
    """Outcome of a file, shell, or MCP pre-execution policy check."""

    action: PermissionAction
    reason: str | None = None
    updated_env: dict[str, str] | None = None


class TokenUsage(FrozenModel):
    """Token accounting snapshot for a turn, compaction, or session."""

    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0


class TextPart(FrozenModel):
    """UTF-8 text content block."""

    kind: Literal["text"] = "text"
    text: str


class ImagePart(FrozenModel):
    """Base64 multimodal image block."""

    kind: Literal["image"] = "image"
    mime_type: str
    data_base64: str


class ResourcePart(FrozenModel):
    """URI-addressed embedded resource block (e.g. from MCP)."""

    kind: Literal["resource"] = "resource"
    uri: str
    mime_type: str | None = None
    text: str | None = None


type ContentPart = Annotated[
    TextPart | ImagePart | ResourcePart,
    Field(discriminator="kind"),
]


class ToolCallSpec(FrozenModel):
    """Normalized outbound tool invocation emitted by a model turn."""

    call_id: ToolCallId
    tool_name: str
    arguments: JsonObject = Field(default_factory=dict)


class ToolResultSpec(FrozenModel):
    """Normalized tool execution result returned to the model."""

    call_id: ToolCallId
    content: tuple[ContentPart, ...]
    is_error: bool = False
    spilled_path: Path | None = None
    structured: JsonObject | None = None


class UserInputChoice(FrozenModel):
    """Labeled enum option inside a structured ask_user prompt."""

    value: str
    title: str
    description: str | None = None


class UserInputField(FrozenModel):
    """Single question descriptor in a structured ask_user request."""

    field_id: str
    title: str
    description: str | None = None
    field_type: Literal["string", "boolean", "integer", "number", "multi"] = "string"
    choices: tuple[UserInputChoice, ...] = ()
    default: JsonValue = None
    allow_freeform: bool = True


class UserInputRequestSpec(FrozenModel):
    """Structured ask_user or MCP elicitation form bubbled to UI or parent session."""

    request_id: RequestId
    session_id: SessionId
    message: str
    fields: tuple[UserInputField, ...]


class UserInputAnswerSet(FrozenModel):
    """User or parent-coordinator response resolving a UserInputRequestSpec."""

    request_id: RequestId
    resolution: Literal["accepted", "declined", "cancelled"]
    answers: dict[str, JsonValue] = Field(default_factory=dict)


class SystemNotification(FrozenModel):
    """Asynchronous runtime event pushed onto a parent session's event queue."""

    source_id: str
    category: Literal["subagent", "shell", "compaction", "dream", "a2a", "ahp"]
    summary: str
    created_at: datetime
    payload: JsonObject = Field(default_factory=dict)
