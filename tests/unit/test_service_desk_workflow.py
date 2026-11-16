import unittest

from Runtime.UseCases.ServiceDeskUsecase.Collections.ToolCatalog import ToolCatalog
from Runtime.UseCases.ServiceDeskUsecase.Collections.ToolPolicyEvaluator import ToolPolicyEvaluator
from Runtime.UseCases.ServiceDeskUsecase.Workflows.MainWorkflow import MainWorkflow


class ServiceDeskWorkflowTests(unittest.TestCase):
    def test_main_workflow_composes_four_shared_state_subgraphs(self) -> None:
        workflow = MainWorkflow()

        self.assertEqual(
            set(workflow.graph.nodes),
            {"__start__", "node_orchestrator", "node_researcher", "node_planner", "node_executor"},
        )

    def test_match_researches_and_stops_at_ticket_consent(self) -> None:
        state = MainWorkflow().graph.invoke(
            {
                "thread_id": "thread-1",
                "user_message": "No puedo acceder a la VPN",
                "objective": "No puedo acceder a la VPN",
                "classification": {"route": "match"},
            }
        )

        self.assertEqual(state["next_action"], "ask_user")
        self.assertEqual(state["ticket_status"], "consent_pending")
        self.assertIsNotNone(state["pending_action"])

    def test_catalog_and_policy_are_deterministic(self) -> None:
        catalog = ToolCatalog()
        definition = catalog.find_by_name("create_ticket")
        decision = ToolPolicyEvaluator().evaluate(definition, "executor", [], [], approved=False)

        self.assertEqual(len(catalog.list_definitions()), 4)
        self.assertFalse(decision.allowed)
        self.assertTrue(decision.requires_approval)


if __name__ == "__main__":
    unittest.main()
