from pydantic import BaseModel

class OrchestratorConfig(BaseModel):
    maximum_clarification_attempts: int = 2