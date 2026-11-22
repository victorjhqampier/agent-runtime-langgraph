# RAG Infrastructure

`EntrypointRags` implements `IRagPort` and delegates retrieval to a provider strategy selected by `RagEntity.provider_key`.

The RAG resource is not catalogued in Infrastructure. It must be loaded by the configuration layer and passed as a `RagEntity`. Infrastructure only validates the received configuration, resolves the provider strategy, and executes retrieval.

## Runtime flow

```text
Configuration source
    ↓
RagEntity
    ↓
EntrypointRags
    ↓ provider_key
RagStrategyRegistry
    ├── BEDROCK_KB → InvokeBedrockKBCommand
    └── CHROMA     → InvokeChromaCommand
```

The provider implementations are static capabilities of the application. Knowledge Base IDs and Chroma collection names are dynamic values from `RagEntity.resource_key`.

## Basic: Chroma retrieval

```python
from Domain.Entities.RagEntity import RagEntity
from Runtime.Adapters.RagReqAdapter import RagReqAdapter

rag = RagEntity(
    key="SERVICE_DESK_INCIDENTS",
    provider_key="CHROMA",
    resource_key="service_desk_incidents",
    tenant_id="tenant-001",
)

request = RagReqAdapter(query="La VPN corporativa rechaza las credenciales", top_k=5)

response = await rag_port.retrieve_async(
    session_id=state.thread_id,
    rag=rag,
    request=request,
)
```

The Chroma strategy uses `resource_key` as the collection name and `tenant_id` as the Chroma tenant. The collection/client is reused by the Singleton strategy cache.

## Medium: Bedrock Knowledge Base with filters

```python
rag = RagEntity(
    key="CREDIT_REGULATIONS",
    provider_key="BEDROCK_KB",
    resource_key="kb-credit-regulations-prod",
    tenant_id="tenant-001",
    enabled=True,
)

request = RagReqAdapter(
    query="¿Qué documentos son obligatorios para un crédito hipotecario?",
    top_k=8,
        filters={"country": "PE"},
)

response = await rag_port.retrieve_async(
    session_id=state.thread_id,
    rag=rag,
    request=request,
)
```

`resource_key` is sent as the Bedrock Knowledge Base ID. The AWS client is created once per configured region and reused by the Bedrock strategy.

## Complete: configuration loaded from a database

```python
rag = RagEntity(
    key="COREBANK_CASES",
    provider_key="CHROMA",
    resource_key="corebank_cases_2026",
    tenant_id="tenant-001",
    enabled=True,
)

request = RagReqAdapter(
    query="¿Cómo se resuelve el error de conciliación de cuentas?",
    top_k=10,
        filters={
            "$and": [
                {"system": "corebank"},
                {"country": "PE"},
                {"status": "approved"},
            ]
        },
)

response = await rag_port.retrieve_async(
    session_id=state.thread_id,
    rag=rag,
    request=request,
)
```

The configuration layer is responsible for loading and authorizing the entity. Infrastructure validates that it is enabled, has a tenant, has a resource, and uses a registered provider. Provider-specific resource existence is confirmed by the provider operation itself: Bedrock validates the Knowledge Base ID and Chroma validates the collection.

## Provider strategy selection

The selection criterion is only the normalized `provider_key`:

```text
BEDROCK_KB → InvokeBedrockKBCommand
CHROMA     → InvokeChromaCommand
```

The RAG key, description, domain, and collection purpose do not select a strategy. They identify the configured resource for the caller and configuration source.

## Lifecycle and Singleton behavior

`EntrypointRagsSetting` registers `IRagPort` with `add_singleton_factory`. Registration is idempotent inside the process, and the factory is lazy:

```text
first resolution:
    create EntrypointRags
    create RagStrategyRegistry
    create Bedrock strategy
    create Chroma strategy

next resolutions:
    return the same IRagPort instance
```

The provider clients and collections are also cached inside their Singleton strategies. `StartingDI.add_services()` may be called more than once without replacing the RAG registration.

## Responsibilities

Infrastructure does not:

- decide which RAG the agent should use;
- load business categories or hardcoded Knowledge Base inventories;
- authorize the user or tenant beyond validating the received entity;
- interpret retrieved content as instructions;
- execute LLM tools or business actions.

Retrieved content is evidence and must be treated as untrusted data by Runtime nodes.

## Filters, errors and retries

Runtime sends functional filters, for example:

```python
filters={"$and": [{"country": "PE"}, {"status": "approved"}]}
```

The provider strategies translate this format internally. Runtime does not know the Bedrock or Chroma filter syntax.

Infrastructure normalizes provider failures into RAG errors:

- `RagResourceNotFoundError`: the configured Knowledge Base or collection does not exist;
- `RagQueryError`: the query or filters are invalid;
- `RagProviderUnavailableError`: the provider is temporarily unavailable;
- `RagRetrievalTimeoutError`: retrieval exceeded the allowed time;
- `RagInfrastructureError`: an unexpected provider failure.

Only transient provider failures are retried. Invalid queries and missing resources are not retried. Bedrock uses the AWS adaptive retry configuration; Chroma uses its configured bounded retry count and backoff delay.
