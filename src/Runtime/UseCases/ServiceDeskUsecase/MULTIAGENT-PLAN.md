# ServiceDesk Multiagent — Plan y bitácora

**Estado:** Fase 1 iniciada; contratos, estado compartido y subgrafos base implementados.  
**Caso de uso destino:** `src/Runtime/UseCases/ServiceDeskUsecase/`  
**Caso a retirar al terminar:** `src/Runtime/UseCases/AttendIncident/`  
**Documento funcional de referencia:** `src/Runtime/UseCases/ServiceDeskUsecase/FLOWS.md`

## 1. Objetivo

Construir un runtime de ServiceDesk multiagente semiautónomo, con una sola identidad conversacional visible para el usuario. Debe comprender la solicitud, investigar con fuentes autorizadas, solicitar datos o consentimiento cuando corresponda y ejecutar únicamente acciones aprobadas y verificables.

```text
LLM propone intención, delegación y tool call
Runtime controla estado, rutas, autorización y efectos externos
Infrastructure integra LLM, RAG, ticketing y persistencia
```

No son agentes que conversan libremente entre sí: son subgrafos especializados, coordinados por un workflow principal y conectados mediante estado y contratos estructurados.

## 2. Agentes y nombres técnicos

Los IDs `AG-0*` se usan sólo en documentación y auditoría.

| ID | Nombre técnico | Responsabilidad |
|---|---|---|
| AG-00 | `OrchestratorAgent` | Clasifica, coordina, conversa y decide la próxima delegación. |
| AG-01 | `ResearcherAgent` | Investiga evidencia autorizada e informa incertidumbre o datos faltantes. |
| AG-02 | `PlannerAgent` | Construye planes con precondiciones y riesgos cuando exista un caso real. |
| AG-03 | `ExecutorAgent` | Ejecuta operaciones permitidas con política, idempotencia y conciliación. |

Nodos del grafo principal:

```text
node_orchestrator
node_researcher
node_planner
node_executor
```

## 3. Arquitectura aprobada

```text
MainWorkflow
  ├─ node_orchestrator → OrchestratorWorkflow
  ├─ node_researcher   → ResearcherWorkflow
  ├─ node_planner      → PlannerWorkflow
  └─ node_executor     → ExecutorWorkflow
```

- `MainWorkflow` compone los cuatro subgrafos y controla todas las rutas entre ellos.
- Los subgrafos pueden tener nodos, prompts, configuración, modelo LLM y tool catalog diferentes.
- `PlannerWorkflow` estará registrado desde el MVP, pero no se invocará hasta que exista una necesidad real de planificación.
- Capacidades nuevas se agregan con catálogo, políticas y adaptadores; no con agentes adicionales.

## 4. Estado y persistencia

### Estado único compartido

Existirá un único `ServiceDeskState` durable. Todos los agentes lo leen. No tendrán historial conversacional durable separado.

| Propietario | Campos principales |
|---|---|
| `OrchestratorAgent` | `objective`, `classification`, `orchestrator_phase`, `delegation`, `response_text`, `resolution_status`, `interrupt` |
| `ResearcherAgent` | `research_result`, `evidence`, `citations`, `missing_data` |
| `PlannerAgent` | `plan_result`, `risks`, `preconditions` |
| `ExecutorAgent` | `pending_action`, `operation_id`, `idempotency_key`, `execution_result`, `ticket_status` |
| Runtime / Presentation | Identidad validada, tenant, roles, scopes, correlación y metadatos de transporte |

Colecciones con posible escritura de varios nodos requieren reducers:

```text
conversation_history
audit_events
citations
attempted_solutions
tool_call_history
```

Los campos de valor único tienen dueño definido; no habrá escritura libre por todos los agentes.

### Checkpointer único

- Un único backend/checkpointer durable, configurado únicamente al compilar `MainWorkflow`.
- Backend elegido: Amazon DynamoDB mediante `langgraph-checkpoint-aws` y `DynamoDBSaver`.
- Un único `thread_id` estable por conversación.
- Los subgrafos no crean checkpointers propios; heredan el del padre.
- LangGraph puede crear namespaces internos de subgrafos bajo el mismo `thread_id`; no son memorias separadas por agente.

### Retención y tamaño

- Compactar historial como hechos estructurados y conservar los últimos turnos necesarios.
- No persistir prompts renderizados, secretos, contraseñas, OTP ni credenciales.
- Configurar TTL para hilos cerrados y política de retención explícita.
- Usar compresión y S3 offloading para snapshots que superen el límite práctico de DynamoDB.
- Compartir estado no implica enviar el estado completo al LLM: cada prompt recibe una proyección mínima y autorizada.

## 5. Orquestación y reentrada

`OrchestratorAgent` no reclasifica el caso entero al volver de un especialista. Se usará `orchestrator_phase`:

```text
classify
coordinate
ask_user
finalize
```

```text
START
  → OrchestratorAgent (classify)
  → [respond | ask_user | ResearcherAgent | PlannerAgent | ExecutorAgent]
  → OrchestratorAgent (coordinate)
  → [respond | ask_user | nueva delegación | finalize]
  → END
```

`OrchestratorAgent` es el único responsable de la conversación visible, aclaraciones y mensajes de aprobación.

## 6. Human in the loop

El MVP tiene un solo tipo de aprobación: consentimiento explícito del usuario autenticado para crear un ticket.

```text
ExecutorAgent
  → prepara operación y valida política
  → retorna listo para ejecutar o consentimiento requerido

OrchestratorAgent
  → crea PendingAction durable
  → solicita consentimiento con interrupt()
  → recibe Command(resume=...)
  → delega nuevamente al ExecutorAgent

ExecutorAgent
  → revalida identidad, roles/scopes, catálogo, parámetros y consentimiento
  → ejecuta o concilia el resultado
```

`PendingAction` incluirá como mínimo:

```text
action_id
operation
approved_parameters_hash
requesting_user_id
created_at
expires_at
approval_status
```

El consentimiento se vincula a una acción concreta y parámetros concretos.

## 7. Tool calling y catálogo

### Capa seleccionada

Se adoptará `langchain-aws` en Infrastructure para normalizar Bedrock, tools y mensajes de tool calling. Domain y Runtime no dependerán de tipos concretos de LangChain, Bedrock o AWS.

### Regla de control

```text
LLM solicita una tool
  → Runtime valida tool, identidad, tenant, roles/scopes, parámetros y política
  → Adapter autorizado ejecuta
  → Runtime normaliza ToolResult
  → resultado vuelve al LLM o al subgrafo
```

No habrá ejecución directa y no gobernada de tools solicitadas por el LLM. Las tools de escritura no se invocan mediante un `ToolNode` genérico sin política.

### Tool Registry MVP

Fuente de verdad: configuración declarativa y versionada en código.

| ID | Nombre | Tipo | Operación |
|---|---|---|---|
| T01 | `search_regulations` | RAG | READ |
| T02 | `search_incidents` | RAG | READ |
| T03 | `create_ticket` | API | WRITE |
| T04 | `get_ticket_status` | API | READ |

Cada definición incluirá:

```text
tool_id
version
enabled
input_schema_version
functional_type
integration_type
operation
risk_level
allowed_agents
required_roles_or_scopes
timeout
retry_policy
approval_requirement
idempotency_requirement
adapter_reference
```

La autorización se basa en roles/scopes de `UserContext` y se vuelve a evaluar inmediatamente antes de ejecutar.

## 8. Concurrencia, idempotencia y fallos

- T01/T02 pueden ejecutarse en paralelo si son independientes; sus colecciones usarán reducers deterministas.
- Toda escritura es serial por hilo.
- Habrá un lease/lock distribuido por `thread_id`, implementado con escritura condicional en DynamoDB. No es un segundo checkpointer ni otro estado conversacional.
- Para `WRITE/EXECUTE`, `operation_id` e `idempotency_key` deben derivarse o persistirse desde estado durable antes de llamar al proveedor.
- Un timeout o confirmación perdida produce `outcome_unknown`; se concilia antes de una nueva escritura.
- No se afirma éxito sin confirmación real del proveedor.
- Fallo de LLM, formato inválido o reintentos agotados: fail-safe, sin tools ni acciones externas, con auditoría y respuesta segura.

Límites estrictos y configurables por turno/hilo:

```text
máximo de delegaciones
máximo de tool calls
máximo de aclaraciones
máximo de iteraciones
presupuesto de latencia
presupuesto de costo
reintentos por proveedor
```

## 9. Contratos iniciales

Definir y versionar antes de nodos o prompts:

```text
ServiceDeskState
DelegationRequest
ResearchResult
PlanResult
ExecutionPreparationResult
ExecutionResult
PendingAction
ToolDefinition
ToolCall
ToolResult
PolicyDecision
AuditEvent
```

Los subgrafos devuelven contratos estructurados, nunca texto libre como interfaz entre agentes.

## 10. Fases de implementación

### Fase 1 — Fundaciones y contratos

- Definir `ServiceDeskState`, reducers, dueños de campos e input/output schemas.
- Crear contratos de delegación, investigación, ejecución, política, tools y auditoría.
- Definir proyecciones autorizadas por agente, estados funcionales, fases y presupuestos.

### Fase 2 — Persistencia y concurrencia

- Incorporar `langgraph-checkpoint-aws`.
- Implementar y registrar `DynamoDBSaver` desde el composition root autorizado.
- Crear recursos DynamoDB/S3, TTL, cifrado, recuperación y offloading.
- Implementar lease por `thread_id`.
- Probar reinicio, interrupción y reanudación.

### Fase 3 — Catálogo, política y adaptadores

- Implementar catálogo versionado para T01-T04.
- Implementar discovery determinista por agente, roles/scopes y estado de tool.
- Implementar policy evaluator, adapter resolver y schemas Pydantic de argumentos/resultados.
- Auditar discovery, denegación, llamada y resultado.

### Fase 4 — LLM y tool calling

- Agregar `langchain-aws` en Infrastructure.
- Crear adaptadores de razonamiento independientes del proveedor para Orchestrator, Researcher y Planner.
- Configurar modelos por agente; AG-03 sólo puede usar LLM opcional para resumir/explicar, nunca para autorizar o ejecutar.
- Implementar ciclo controlado de tool call y `ToolResult`.

### Fase 5 — Subgrafos y MainWorkflow

- Implementar `OrchestratorWorkflow` con `classify`, `coordinate`, `ask_user` y `finalize`.
- Implementar `ResearcherWorkflow` con T01/T02 paralelas, evidencia y citas.
- Registrar `PlannerWorkflow` sin invocarlo en MVP.
- Implementar `ExecutorWorkflow` con política, consentimiento, idempotencia, T03/T04 y conciliación.
- Componer los cuatro subgrafos en `MainWorkflow` con el único estado/checkpointer.

### Fase 6 — HITL, memoria y respuesta

- Implementar `PendingAction`, `interrupt()` y `Command(resume=...)` bajo control de `OrchestratorAgent`.
- Implementar compactación: resumen estructurado más últimos turnos.
- Implementar respuesta única, citas y estados semánticos.

### Fase 7 — Pruebas y observabilidad

- Convertir los trece escenarios de `FLOWS.md` en pruebas con tools simuladas.
- Probar concurrencia, timeout, outcome unknown, conciliación, prompt injection, política denegada, permisos revocados y tools deshabilitadas.
- Verificar auditoría y ejecutar formato, lint, typecheck, compilación y tests unitarios.

### Fase 8 — Sustitución de AttendIncident

- Registrar `ServiceDeskUsecase` y `MainWorkflow` en `Presentation/StartingDI.py`.
- Actualizar adapters, endpoints y pruebas.
- Verificar paridad MVP y criterios de aceptación.
- Retirar `AttendIncident`, wiring, tests y proveedores exclusivamente heredados sólo tras aprobar todas las fases previas.
- No borrar infraestructura reutilizable ni cambios ajenos sin auditoría.

## 11. Criterios complementarios

- Un solo backend DynamoDB/checkpointer y un `thread_id` por conversación.
- Ningún subgrafo crea persistencia durable independiente.
- Cada agente recibe un contexto de prompt mínimo y autorizado.
- Cada aprobación refiere una `PendingAction` vigente y concreta.
- Dos solicitudes simultáneas del mismo `thread_id` no duplican escrituras.
- Un timeout de T03 no provoca nueva creación sin conciliación.
- Fallo LLM nunca ejecuta tools ni acciones externas.
- Catálogo y política son auditables por versión.

## 12. Bitácora de decisiones cerradas

| Fecha | Tema | Decisión | Estado |
|---|---|---|---|
| 2026-11-14 | Patrón | `MainWorkflow` con cuatro subgrafos | Cerrado |
| 2026-11-14 | Nombres | Orchestrator, Researcher, Planner y Executor; AG-0* sólo documental | Cerrado |
| 2026-11-14 | Estado | Un único `ServiceDeskState` compartido | Cerrado |
| 2026-11-14 | Persistencia | Un checkpointer/back-end configurado en `MainWorkflow` | Cerrado |
| 2026-11-14 | Backend | DynamoDB con `langgraph-checkpoint-aws` | Cerrado |
| 2026-11-14 | Contexto LLM | Proyección mínima autorizada por agente | Cerrado |
| 2026-11-14 | Tool calling | `langchain-aws` dentro de Infrastructure | Cerrado |
| 2026-11-14 | Catálogo MVP | Declarativo y versionado en código | Cerrado |
| 2026-11-14 | Tools MVP | T01, T02, T03 y T04 | Cerrado |
| 2026-11-14 | Autorización | Roles/scopes y revalidación antes de ejecutar | Cerrado |
| 2026-11-14 | Aprobación | Consentimiento explícito del usuario autenticado | Cerrado |
| 2026-11-14 | Concurrencia | Lecturas paralelas, escrituras seriales, lease por hilo | Cerrado |
| 2026-11-14 | Fallo LLM | Fail-safe, sin tools ni acciones externas | Cerrado |
| 2026-11-14 | Planner MVP | Registrado, no invocado hasta caso real | Cerrado |
| 2026-11-14 | Historial | Resumen estructurado más últimos turnos | Cerrado |
| 2026-11-14 | Límites | Configurables y estrictos por turno/hilo | Cerrado |
| 2026-11-14 | AttendIncident | Retiro tras paridad, pruebas y wiring nuevo | Cerrado |

## 13. Pendientes de ejecución

- Precisar nombres y versionado final de schemas Python.
- Determinar valores concretos de budgets, TTL, retención y tamaño de resumen.
- Confirmar contrato real de iTop: idempotencia, correlación, consulta y reconciliación.
- Seleccionar modelos por agente mediante pruebas de calidad, tool calling, latencia y costo.
- Diseñar IAM de DynamoDB/S3 y recursos de despliegue.
- Implementar y validar los trece escenarios de aceptación.

## 14. Bitácora de implementación

| Fecha | Tarea | Estado | Evidencia |
|---|---|---|---|
| 2026-11-15 | Definir `ServiceDeskState` compartido con reducers | Cerrada | `States/ServiceDeskState.py` |
| 2026-11-15 | Definir contratos estructurados de agentes, tools, política y auditoría | Cerrada | `Schemas/AgentContracts.py` |
| 2026-11-15 | Crear subgrafos base de Orchestrator, Researcher, Planner y Executor | Cerrada | `Agents/*Agent/*Workflow.py` |
| 2026-11-15 | Componer los cuatro subgrafos en `MainWorkflow` | Cerrada | `Workflows/MainWorkflow.py` |
| 2026-11-15 | Crear catálogo versionado T01-T04 y evaluador de política | Cerrada | `Collections/ToolCatalog.py`, `ToolPolicyEvaluator.py` |
| 2026-11-15 | Añadir dependencias `langchain-aws` y `langgraph-checkpoint-aws` | Cerrada | `pyproject.toml`, `uv.lock` |
| 2026-11-15 | Preparar configuración de `DynamoDBSaver` sin activar aún el wiring productivo | Cerrada | `Infrastructure/Memories/AwsDynamoDbMemory/` |
| 2026-11-15 | Validar formato, lint, pyrefly y pruebas base del nuevo workflow | Cerrada | `tests/unit/test_service_desk_workflow.py` |
| 2026-11-15 | Registrar ServiceDesk en DI y retirar AttendIncident | Pendiente | Requiere completar MVP, adapters y pruebas de paridad |
