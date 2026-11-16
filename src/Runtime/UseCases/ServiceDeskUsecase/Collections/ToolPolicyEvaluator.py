from Runtime.UseCases.ServiceDeskUsecase.Schemas.AgentContracts import PolicyDecision, ToolDefinition


class ToolPolicyEvaluator:
    """Deterministic policy gate applied before every tool execution."""

    def evaluate(self, definition: ToolDefinition | None, agent: str, roles: list[str], scopes: list[str], approved: bool = False) -> PolicyDecision:
        if definition is None:
            return PolicyDecision(allowed=False, reason="Tool is not registered", policy_version="1")
        if not definition.enabled:
            return PolicyDecision(allowed=False, reason="Tool is disabled", policy_version="1")
        if agent not in definition.allowed_agents:
            return PolicyDecision(allowed=False, reason="Agent is not allowed to use this tool", policy_version="1")
        granted = set(roles) | set(scopes)
        if not set(definition.required_roles_or_scopes).issubset(granted):
            return PolicyDecision(allowed=False, reason="User lacks the required role or scope", policy_version="1")
        if definition.requires_approval and not approved:
            return PolicyDecision(allowed=False, reason="Explicit user approval is required", policy_version="1", requires_approval=True)
        return PolicyDecision(allowed=True, reason="Policy allows the operation", policy_version="1")
