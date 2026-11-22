"""Ejemplos de configuraciones RAG para documentación y pruebas."""

RAG_ENTITY_EXAMPLES: list[dict[str, object]] = [
    {
        "key": "CREDIT_REGULATIONS",
        "description": "Normativas, políticas y regulaciones aplicables a los productos y procesos de crédito.",
        "provider_key": "BEDROCK_KB",
        "resource_key": "kb-credit-regulations",
        "tenant_id": "tenant-001",
        "enabled": True,
        "configuration_ref": "rag/credit-regulations",
    },
    {
        "key": "SERVICE_DESK_INCIDENTS",
        "description": "Incidentes históricos del Service Desk, incluyendo síntomas, diagnósticos y soluciones aplicadas.",
        "provider_key": "CHROMA",
        "resource_key": "service_desk_incidents",
        "tenant_id": "tenant-001",
        "enabled": True,
        "configuration_ref": None,
    },
    {
        "key": "SERVICE_DESK_COMMON_CASES",
        "description": "Casos frecuentes del Service Desk con procedimientos estándar para su análisis y resolución.",
        "provider_key": "BEDROCK_KB",
        "resource_key": "kb-service-desk-common-cases",
        "tenant_id": "tenant-001",
        "enabled": True,
        "configuration_ref": "rag/service-desk-common-cases",
    },
    {
        "key": "COREBANK_CASES",
        "description": "Casos operativos y técnicos relacionados con el sistema CoreBank y sus procedimientos de atención.",
        "provider_key": "CHROMA",
        "resource_key": "corebank_cases",
        "tenant_id": "tenant-001",
        "enabled": True,
        "configuration_ref": None,
    },
]
