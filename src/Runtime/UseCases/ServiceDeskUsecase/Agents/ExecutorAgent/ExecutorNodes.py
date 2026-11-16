# ********************************************************************************************************
# * Copyright © 2026 Arify Labs - All rights reserved.
# *
# * Info                  : Nodes for the `attend_incident` use case workflow.
# *
# * By                    : Victor Jhampier Caxi Maquera
# * Email/Mobile/Phone    : victorjhampier@gmail.com | 968991714
# *
# * Creation date         : 08/11/2026
# *
# **********************************************************************************************************
from Domain.Containers.DependencyInjection.CoreServices import CoreServices as Services
from Runtime.Ports.IAgentCapabilityQueryPort import IAgentCapabilityQueryPort
from Runtime.Ports.IChatLlmPort import IChatLlmPort
from Runtime.Ports.IDecisionalModelPort import IDecisionalModelPort
from Runtime.Ports.IRagPort import IRagPort
from Runtime.Ports.IServiceDeskPort import IServiceDeskPort
import hashlib
from datetime import UTC, datetime, timedelta


class ExecutorAgentNodes:
    def __init__(self):
        self._agent_capability_query:IAgentCapabilityQueryPort = Services.get_dependency(IAgentCapabilityQueryPort)
        self._chat_llm:IChatLlmPort = Services.get_dependency(IChatLlmPort)
        self._decisional_model:IDecisionalModelPort = Services.get_dependency(IDecisionalModelPort)
        self._rag:IRagPort = Services.get_dependency(IRagPort)
        self._service_desk:IServiceDeskPort = Services.get_dependency(IServiceDeskPort)

    def prepare(self, state: dict) -> dict:
        if state.get("pending_action"):
            return {"ticket_status": "consent_pending", "execution_preparation": {"outcome": "approval_required", "operation": "create_ticket"}}
        summary = state.get("objective") or state.get("user_message", "")
        action_id = hashlib.sha256(f"{state.get('thread_id', '')}:{summary}".encode()).hexdigest()
        now = datetime.now(UTC)
        return {
            "execution_preparation": {
                "outcome": "approval_required",
                "operation": "create_ticket",
                "parameters": {"summary": summary},
            },
            "pending_action": {
                "action_id": action_id,
                "operation": "create_ticket",
                "parameters": {"summary": summary},
                "approved_parameters_hash": hashlib.sha256(summary.encode()).hexdigest(),
                "requesting_user_id": str((state.get("user_context") or {}).get("user_id", "unknown")),
                "created_at": now.isoformat(),
                "expires_at": (now + timedelta(minutes=15)).isoformat(),
                "approval_status": "pending",
            },
            "ticket_status": "consent_pending",
            "resolution_status": "unresolved",
        }
