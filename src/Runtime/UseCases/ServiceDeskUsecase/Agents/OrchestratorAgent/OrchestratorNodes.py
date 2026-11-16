from Domain.Containers.DependencyInjection.CoreServices import CoreServices as Services
from Runtime.Ports.IAgentCapabilityQueryPort import IAgentCapabilityQueryPort
from Runtime.Ports.IChatLlmPort import IChatLlmPort
from Runtime.Ports.IDecisionalModelPort import IDecisionalModelPort
from Runtime.Ports.IRagPort import IRagPort
from Runtime.Ports.IServiceDeskPort import IServiceDeskPort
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

class OrchestratorNodes:
    def __init__(self):
        self._agent_capability_query:IAgentCapabilityQueryPort = Services.get_dependency(IAgentCapabilityQueryPort)
        self._chat_llm:IChatLlmPort = Services.get_dependency(IChatLlmPort)
        self._decisional_model:IDecisionalModelPort = Services.get_dependency(IDecisionalModelPort)
        self._rag:IRagPort = Services.get_dependency(IRagPort)
        self._service_desk:IServiceDeskPort = Services.get_dependency(IServiceDeskPort)

    def decide(self, state: dict) -> dict:
        classification = dict(state.get("classification") or {})
        route = classification.get("route")
        research_result = state.get("research_result") or {}

        if route is None:
            route = "ambiguous" if not state.get("objective") and not state.get("user_message") else "match"
            classification["route"] = route

        if route == "ambiguous":
            return {
                "classification": classification,
                "orchestrator_phase": "ask_user",
                "next_action": "ask_user",
                "response_text": "Necesito más información para entender tu solicitud.",
                "resolution_status": "investigating",
            }
        if route in {"small_talk", "out_of_scope", "unsupported"}:
            return {
                "classification": classification,
                "orchestrator_phase": "finalize",
                "next_action": "respond",
                "response_text": self.build_scope_response(route),
                "resolution_status": "closed_without_resolution",
            }
        if research_result.get("outcome") == "evidence_found":
            return {
                "orchestrator_phase": "finalize",
                "next_action": "respond",
                "response_text": "Encontré evidencia autorizada para continuar con la atención.",
                "resolution_status": "solution_proposed",
            }
        if research_result.get("outcome") == "need_data":
            return {
                "orchestrator_phase": "ask_user",
                "next_action": "ask_user",
                "response_text": "Necesito algunos datos adicionales para continuar.",
                "resolution_status": "investigating",
            }
        if state.get("pending_action"):
            return {"orchestrator_phase": "ask_user", "next_action": "ask_user"}
        if research_result.get("outcome") in {"no_evidence", "unauthorized", "failed"}:
            return {
                "orchestrator_phase": "coordinate",
                "next_action": "execute",
                "resolution_status": "unresolved",
            }
        next_action = "plan" if classification.get("next_action") == "plan" else "research"
        return {
            "orchestrator_phase": "coordinate",
            "next_action": next_action,
            "resolution_status": "investigating",
        }

    def build_scope_response(self, route: str) -> str:
        responses = {
            "small_talk": "¡Hola! ¿En qué puedo ayudarte?",
            "out_of_scope": "Estoy especializado en soporte tecnológico corporativo.",
            "unsupported": "No tengo habilitada esa capacidad, pero puedo investigar el problema o registrar una incidencia.",
        }
        return responses[route]
