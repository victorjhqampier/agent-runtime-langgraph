from typing import Any, Literal, cast

from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph

from Runtime.Ports.IRuntimeGraphPort import IRuntimeGraphPort
from Runtime.UseCases.ServiceDeskUsecase.Agents.ExecutorAgent.ExecutorWorkflow import ExecutorWorkflow
from Runtime.UseCases.ServiceDeskUsecase.Agents.OrchestratorAgent.OrchestratorWorkflow import OrchestratorWorkflow
from Runtime.UseCases.ServiceDeskUsecase.Agents.PlannerAgent.PlannerWorkflow import PlannerWorkflow
from Runtime.UseCases.ServiceDeskUsecase.Agents.ResearcherAgent.ResearcherWorkflow import ResearcherWorkflow
from Runtime.UseCases.ServiceDeskUsecase.States.ServiceDeskState import ServiceDeskState


class MainWorkflow(IRuntimeGraphPort):
    """Parent graph that coordinates the four shared-state ServiceDesk subgraphs."""

    def __init__(self, checkpointer: BaseCheckpointSaver | None = None) -> None:
        self.orchestrator = OrchestratorWorkflow()
        self.researcher = ResearcherWorkflow()
        self.planner = PlannerWorkflow()
        self.executor = ExecutorWorkflow()
        self.graph = self.build_graph(checkpointer)

    def build_graph(self, checkpointer: BaseCheckpointSaver | None = None):
        workflow = StateGraph(ServiceDeskState)  # type: ignore[bad-specialization]
        workflow.add_node("node_orchestrator", self.orchestrator.graph)
        workflow.add_node("node_researcher", self.researcher.graph)
        workflow.add_node("node_planner", self.planner.graph)
        workflow.add_node("node_executor", self.executor.graph)
        workflow.add_edge(START, "node_orchestrator")
        workflow.add_conditional_edges(
            "node_orchestrator",
            self.route_after_orchestrator,
            {
                "research": "node_researcher",
                "plan": "node_planner",
                "execute": "node_executor",
                "respond": END,
                "ask_user": END,
                "finalize": END,
            },
        )
        workflow.add_edge("node_researcher", "node_orchestrator")
        workflow.add_edge("node_planner", "node_orchestrator")
        workflow.add_edge("node_executor", "node_orchestrator")
        return workflow.compile(checkpointer=checkpointer)

    def route_after_orchestrator(self, state: ServiceDeskState) -> Literal["research", "plan", "execute", "respond", "ask_user", "finalize"]:
        return cast(Literal["research", "plan", "execute", "respond", "ask_user", "finalize"], state.get("next_action", "ask_user"))

    async def ainvoke(self, graph_input: dict[str, Any], config: dict[str, Any]) -> dict[str, Any]:
        state = await self.graph.ainvoke(graph_input, cast(RunnableConfig, config))
        return dict(state)
