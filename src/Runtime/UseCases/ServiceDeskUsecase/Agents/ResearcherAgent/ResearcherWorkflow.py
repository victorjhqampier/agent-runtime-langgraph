from langgraph.graph import END, START, StateGraph

from Runtime.UseCases.ServiceDeskUsecase.Agents.ResearcherAgent.ResearchNodes import ResearcherNodes
from Runtime.UseCases.ServiceDeskUsecase.States.ServiceDeskState import ServiceDeskState


class ResearcherWorkflow:
    def __init__(self) -> None:
        self.nodes = ResearcherNodes()
        self.graph = self.build_graph()

    def build_graph(self):
        workflow = StateGraph(ServiceDeskState)  # type: ignore[bad-specialization]
        workflow.add_node("node_research", self.nodes.research)
        workflow.add_edge(START, "node_research")
        workflow.add_edge("node_research", END)
        return workflow.compile()
