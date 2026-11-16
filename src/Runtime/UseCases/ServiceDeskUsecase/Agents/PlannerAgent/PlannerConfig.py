from pydantic import BaseModel


class PlannerConfig(BaseModel):
    maximum_plan_steps: int = 8
    maximum_plan_revisions: int = 2
