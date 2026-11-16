from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class ServiceDeskContract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class DelegationRequest(ServiceDeskContract):
    target: Literal["researcher", "planner", "executor"]
    objective: str = Field(min_length=1)
    reason: str = Field(min_length=1)
    required_tools: list[str] = Field(default_factory=list)


class ResearchFinding(ServiceDeskContract):
    content: str = Field(min_length=1)
    source_id: str = Field(min_length=1)
    source_version: str | None = None
    confidence: Literal["low", "medium", "high"] = "medium"


class ResearchResult(ServiceDeskContract):
    outcome: Literal["evidence_found", "need_data", "no_evidence", "unauthorized", "failed"]
    findings: list[ResearchFinding] = Field(default_factory=list)
    citations: list[dict[str, Any]] = Field(default_factory=list)
    missing_data: list[str] = Field(default_factory=list)
    attempted_tools: list[str] = Field(default_factory=list)


class PlanStep(ServiceDeskContract):
    order: int = Field(ge=1)
    description: str = Field(min_length=1)
    preconditions: list[str] = Field(default_factory=list)
    risk: Literal["low", "medium", "high"] = "low"


class PlanResult(ServiceDeskContract):
    outcome: Literal["not_required", "ready", "blocked", "failed"]
    steps: list[PlanStep] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    preconditions: list[str] = Field(default_factory=list)


class PendingAction(ServiceDeskContract):
    action_id: str = Field(min_length=1)
    operation: Literal["create_ticket"]
    parameters: dict[str, Any] = Field(default_factory=dict)
    approved_parameters_hash: str = Field(min_length=1)
    requesting_user_id: str = Field(min_length=1)
    created_at: datetime
    expires_at: datetime
    approval_status: Literal["pending", "approved", "declined", "expired"] = "pending"


class ExecutionPreparationResult(ServiceDeskContract):
    outcome: Literal["approval_required", "ready", "denied", "failed"]
    operation: str
    parameters: dict[str, Any] = Field(default_factory=dict)
    reason: str | None = None


class ExecutionResult(ServiceDeskContract):
    outcome: Literal["confirmed", "failed", "unknown", "denied"]
    operation_id: str
    external_reference: str | None = None
    reason: str | None = None
    reconciled: bool = False


class ToolDefinition(ServiceDeskContract):
    tool_id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    version: str = Field(min_length=1)
    enabled: bool = True
    input_schema_version: str = "1"
    functional_type: Literal["KNOWLEDGE", "QUERY", "ACTION"]
    integration_type: Literal["RAG", "REST_API"]
    operation: Literal["READ", "WRITE"]
    risk_level: Literal["L1", "L2", "L3", "L4"]
    allowed_agents: list[Literal["orchestrator", "researcher", "planner", "executor"]] = Field(default_factory=list)
    required_roles_or_scopes: list[str] = Field(default_factory=list)
    timeout_seconds: float = Field(gt=0, le=120)
    requires_approval: bool = False
    requires_idempotency: bool = False
    adapter_reference: str = Field(min_length=1)


class ToolCall(ServiceDeskContract):
    tool_name: str = Field(min_length=1)
    arguments: dict[str, Any] = Field(default_factory=dict)
    call_id: str = Field(min_length=1)


class ToolResult(ServiceDeskContract):
    call_id: str = Field(min_length=1)
    tool_name: str = Field(min_length=1)
    outcome: Literal["success", "denied", "failed", "unknown"]
    data: dict[str, Any] = Field(default_factory=dict)
    reason: str | None = None


class PolicyDecision(ServiceDeskContract):
    allowed: bool
    reason: str = Field(min_length=1)
    policy_version: str = Field(min_length=1)
    requires_approval: bool = False


class AuditEvent(ServiceDeskContract):
    event_type: str = Field(min_length=1)
    actor: str = Field(min_length=1)
    timestamp: datetime
    data: dict[str, Any] = Field(default_factory=dict)
