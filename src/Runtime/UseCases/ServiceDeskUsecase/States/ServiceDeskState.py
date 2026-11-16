import operator
from typing import Annotated, Any, Literal

from typing_extensions import TypedDict


class ServiceDeskState(TypedDict, total=False):
    """Shared durable state for the ServiceDesk parent graph and subgraphs."""

    thread_id: str
    conversation_id: str
    correlation_id: str
    turn_id: str
    user_message: str
    conversation_history: Annotated[list[dict[str, str]], operator.add]
    conversation_summary: dict[str, Any]
    user_context: dict[str, Any]
    channel: Literal["text", "voice"]
    objective: str
    orchestrator_phase: Literal["classify", "coordinate", "ask_user", "finalize"]
    next_action: Literal["respond", "ask_user", "research", "plan", "execute", "finalize"]
    classification: dict[str, Any]
    delegation: dict[str, Any] | None
    research_result: dict[str, Any] | None
    plan_result: dict[str, Any] | None
    execution_preparation: dict[str, Any] | None
    execution_result: dict[str, Any] | None
    evidence: Annotated[list[dict[str, Any]], operator.add]
    citations: Annotated[list[dict[str, Any]], operator.add]
    missing_data: Annotated[list[str], operator.add]
    attempted_solutions: Annotated[list[dict[str, Any]], operator.add]
    tool_call_history: Annotated[list[dict[str, Any]], operator.add]
    audit_events: Annotated[list[dict[str, Any]], operator.add]
    pending_action: dict[str, Any] | None
    operation_id: str | None
    idempotency_key: str | None
    ticket_status: Literal["not_requested", "consent_pending", "creation_pending", "created", "failed", "unknown"]
    resolution_status: Literal["investigating", "solution_proposed", "resolved_confirmed", "unresolved", "closed_without_resolution", "failed"]
    response_text: str
    interrupt: dict[str, Any] | None
    iteration_count: int
