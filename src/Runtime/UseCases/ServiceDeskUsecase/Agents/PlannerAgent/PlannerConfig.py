from pydantic import BaseModel

class PlannerConfig(BaseModel):
    maximum_clarification_attempts: int = 2