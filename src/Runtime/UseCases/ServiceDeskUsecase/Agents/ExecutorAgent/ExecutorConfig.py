from pydantic import BaseModel


class ExecutorConfig(BaseModel):
    operation_timeout_seconds: float = 9.0
    maximum_reconciliation_attempts: int = 2
    maximum_retries: int = 2
