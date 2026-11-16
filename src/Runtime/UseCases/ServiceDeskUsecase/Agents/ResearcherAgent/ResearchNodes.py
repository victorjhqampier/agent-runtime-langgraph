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

class ResearcherNodes:
    def __init__(self):
        self._agent_capability_query:IAgentCapabilityQueryPort = Services.get_dependency(IAgentCapabilityQueryPort)
        self._chat_llm:IChatLlmPort = Services.get_dependency(IChatLlmPort)
        self._decisional_model:IDecisionalModelPort = Services.get_dependency(IDecisionalModelPort)
        self._rag:IRagPort = Services.get_dependency(IRagPort)
        self._service_desk:IServiceDeskPort = Services.get_dependency(IServiceDeskPort)

    def research(self, state: dict) -> dict:
        existing_result = state.get("research_result")
        if existing_result:
            return {"research_result": existing_result}
        return {
            "research_result": {
                "outcome": "no_evidence",
                "findings": [],
                "citations": [],
                "missing_data": [],
                "attempted_tools": [],
            },
            "resolution_status": "unresolved",
        }
