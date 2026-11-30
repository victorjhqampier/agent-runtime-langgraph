from enum import StrEnum


class SubAgentsEnum(StrEnum):
    ORCHESTRATOR = "orchestrator"
    RESEARCHER = "researcher"
    PLANNER = "planner"
    EXECUTOR = "executor"
