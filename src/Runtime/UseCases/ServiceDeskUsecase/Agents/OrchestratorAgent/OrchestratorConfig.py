from pydantic import BaseModel


class OrchestratorConfig(BaseModel):
    maximum_intent_clarification_attempts: int = 2
    maximum_delegations_per_turn: int = 4
    maximum_iterations: int = 8
