from langgraph.graph import END, START, StateGraph

from Runtime.UseCases.ServiceDeskUsecase.Agents.ExecutorAgent.ExecutorNodes import ExecutorAgentNodes
from Runtime.UseCases.ServiceDeskUsecase.States.ServiceDeskState import ServiceDeskState


class ExecutorWorkflow:
    def __init__(self) -> None:
        self.nodes = ExecutorAgentNodes()
        self.graph = self.build_graph()

    def build_graph(self):
        workflow = StateGraph(ServiceDeskState)  # type: ignore[bad-specialization]
        workflow.add_node("node_prepare_execution", self.nodes.prepare)
        workflow.add_edge(START, "node_prepare_execution")
        workflow.add_edge("node_prepare_execution", END)
        return workflow.compile()
