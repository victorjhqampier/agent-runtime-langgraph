from pydantic import BaseModel

class ExecutorConfig(BaseModel):
    maximum_clarification_attempts: int = 2