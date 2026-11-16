from Runtime.UseCases.ServiceDeskUsecase.Schemas.AgentContracts import ToolDefinition


class ToolCatalog:
    """Versioned MVP catalog; providers are resolved outside this catalog."""

    def list_definitions(self) -> tuple[ToolDefinition, ...]:
        return (
            ToolDefinition(
                tool_id="T01",
                name="search_regulations",
                version="1",
                functional_type="KNOWLEDGE",
                integration_type="RAG",
                operation="READ",
                risk_level="L1",
                allowed_agents=["researcher"],
                timeout_seconds=9,
                adapter_reference="regulations_rag",
            ),
            ToolDefinition(
                tool_id="T02",
                name="search_incidents",
                version="1",
                functional_type="KNOWLEDGE",
                integration_type="RAG",
                operation="READ",
                risk_level="L1",
                allowed_agents=["researcher"],
                timeout_seconds=9,
                adapter_reference="incidents_rag",
            ),
            ToolDefinition(
                tool_id="T03",
                name="create_ticket",
                version="1",
                functional_type="ACTION",
                integration_type="REST_API",
                operation="WRITE",
                risk_level="L3",
                allowed_agents=["executor"],
                timeout_seconds=9,
                requires_approval=True,
                requires_idempotency=True,
                adapter_reference="ticketing_api",
            ),
            ToolDefinition(
                tool_id="T04",
                name="get_ticket_status",
                version="1",
                functional_type="QUERY",
                integration_type="REST_API",
                operation="READ",
                risk_level="L1",
                allowed_agents=["executor"],
                timeout_seconds=9,
                adapter_reference="ticketing_api",
            ),
        )

    def find_by_name(self, name: str) -> ToolDefinition | None:
        return next((definition for definition in self.list_definitions() if definition.name == name), None)

    def authorized_for(self, agent: str, roles: list[str], scopes: list[str]) -> tuple[ToolDefinition, ...]:
        granted = set(roles) | set(scopes)
        return tuple(
            definition
            for definition in self.list_definitions()
            if definition.enabled and agent in definition.allowed_agents and (not definition.required_roles_or_scopes or set(definition.required_roles_or_scopes).issubset(granted))
        )
