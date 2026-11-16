from langgraph.graph import END, START, StateGraph

from Runtime.UseCases.ServiceDeskUsecase.Agents.OrchestratorAgent.OrchestratorNodes import OrchestratorNodes
from Runtime.UseCases.ServiceDeskUsecase.States.ServiceDeskState import ServiceDeskState


class OrchestratorWorkflow:
    def __init__(self) -> None:
        self.nodes = OrchestratorNodes()
        self.graph = self.build_graph()

    def build_graph(self):
        workflow = StateGraph(ServiceDeskState)  # type: ignore[bad-specialization]
        workflow.add_node("node_orchestrator_decide", self.nodes.decide)
        workflow.add_edge(START, "node_orchestrator_decide")
        workflow.add_edge("node_orchestrator_decide", END)
        return workflow.compile()
