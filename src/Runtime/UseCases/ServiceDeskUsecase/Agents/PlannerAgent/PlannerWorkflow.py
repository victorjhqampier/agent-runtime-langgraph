from langgraph.graph import END, START, StateGraph

from Runtime.UseCases.ServiceDeskUsecase.Agents.PlannerAgent.PlannerNodes import PlannerNodes
from Runtime.UseCases.ServiceDeskUsecase.States.ServiceDeskState import ServiceDeskState


class PlannerWorkflow:
    def __init__(self) -> None:
        self.nodes = PlannerNodes()
        self.graph = self.build_graph()

    def build_graph(self):
        workflow = StateGraph(ServiceDeskState)  # type: ignore[bad-specialization]
        workflow.add_node("node_plan", self.nodes.plan)
        workflow.add_edge(START, "node_plan")
        workflow.add_edge("node_plan", END)
        return workflow.compile()
