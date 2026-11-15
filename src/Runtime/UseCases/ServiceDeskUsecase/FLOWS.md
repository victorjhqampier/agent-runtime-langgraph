# NewAgenticIASemi — Runtime multiagente semiautónomo

**Estado:** Blueprint funcional y arquitectónico **v1.3**, propuesto para revisión. **No hay funcionalidades implementadas ni validadas todavía.**  
**Ámbito del repositorio:** `src/Runtime/UseCases/ServiceDeskUsecase/`  
**Propósito:** Definir el comportamiento conversacional, la coordinación de cuatro agentes, los dos planos arquitectónicos, las capacidades extensibles, la seguridad, la continuidad y **trece conversaciones de aceptación**.

> **Principio rector:** Autonomía para decidir cómo avanzar, autorización para actuar y evidencia para responder. **El usuario conversa con un solo asistente; internamente colaboran agentes especializados.**

## 1. Visión y alcance

Construir un **runtime multiagente semiautónomo, orientado a objetivos**, que comprenda solicitudes, compruebe si puede atenderlas, delegue solo cuando sea necesario, investigue, planifique y ejecute acciones autorizadas. **No es un chatbot RAG**: RAG es una capacidad entre otras; el comportamiento distintivo es conversar con iniciativa, pedir la información que falta, adaptar la estrategia a los resultados, recordar intentos y reconocer límites.

### 1.1 Dominios como etiquetas del catálogo, no agentes

Frontoffice (incidentes y tickets), Backoffice (procedimientos internos), Normativas (políticas y documentación) e Infraestructura (diagnóstico y, en el futuro, acciones controladas). Una petición puede combinar dominios sin crear nuevos agentes o workflows por dominio.

### 1.2 MVP y evolución

| Dimensión | MVP por implementar | Extensiones futuras, no disponibles en el MVP |
|---|---|---|
| Agentes | AG-00 Orchestrator, AG-01 Researcher, AG-02 Planner, AG-03 Executor | **Los mismos cuatro agentes** |
| Conocimiento | RAG de fuentes corporativas autorizadas | Nuevas bases documentales y datos estructurados |
| Operaciones | API de tickets: lectura y creación | APIs Corebank, SSH/Linux, bases de datos, diagnósticos y acciones de infraestructura |
| Conversación | Aclaración, seguimiento, reanudación, respuesta natural | Objetivos de mayor complejidad y planes más largos |
| Gobierno | Catálogo, políticas, consentimiento, auditoría, idempotencia | Autorizaciones reforzadas según riesgo |

**No incluido por defecto:** acceso irrestricto a sistemas, ejecución arbitraria de SQL/comandos/URLs, privilegios autoasignados, afirmaciones sin evidencia o cambios sin autorización. Las herramientas futuras que aparecen en ejemplos son **ilustrativas**.

## 2. Principios arquitectónicos

1. **Objetivo antes que herramienta:** comprender qué quiere lograr el usuario.
2. **Comprobación de alcance en AG-00:** clasificar y verificar si existe una capacidad candidata antes de delegar.
3. **Separación real de responsabilidades:** AG-00 coordina; AG-01 investiga; AG-02 planifica cuando hace falta; AG-03 ejecuta.
4. **Sin redundancia:** el Orquestador no repite el análisis del Investigador; consume resultados estructurados.
5. **Rutas adaptativas:** no existe una cadena fija que obligue a pasar por los cuatro agentes.
6. **Una sola voz al usuario:** no se exponen cambios de agente, prompts ni detalles de herramientas salvo que aporten valor.
7. **Aclaraciones útiles:** preguntar solo cuando una respuesta cambie la siguiente decisión; distinguir intención de datos.
8. **Capacidades extensibles:** catálogo y adaptadores, sin reescribir `MainWorkflow.py` por cada integración.
9. **Autonomía gobernada:** los permisos y efectos externos se controlan fuera del LLM.
10. **Evidencia y honestidad:** separar hipótesis, procedimiento propuesto, resultado confirmado y ausencia de información.
11. **Continuidad:** estado persistente, reanudación, historial de intentos e idempotencia.
12. **Observabilidad y pruebas:** registrar decisiones resumidas, delegaciones y resultados verificables.

## 3. Convenciones permanentes

| ID | Significado | Regla |
|---|---|---|
| `AG-00` | `OrchestratorAgent` | Coordina y responde; único punto de contacto conversacional |
| `AG-01` | `ResearcherAgent` | Investiga y contrasta evidencias |
| `AG-02` | `PlannerAgent` | Construye y revisa planes cuando sean necesarios |
| `AG-03` | `ExecutorAgent` | Ejecuta acciones permitidas y comprueba resultados |
| `O01`, `R01`, `P01`, `E01` | Nodos **propuestos** de cada subgrafo | IDs locales y estables; no equivalen a los antiguos `01–09` |
| `ROUTE-O`, `ROUTE-R`, etc. | Decisiones de enrutamiento | **No son nodos** |
| `I-INTENT`, `I-DATA`, `I-APPROVAL` | Interrupciones lógicas | Su implementación exacta se define al codificar |
| `T01–TXX` | Herramientas registradas | No son agentes ni nodos LangGraph |
| Servicios de catálogo, política y adaptadores | Dependencias internas | No se dibujan como subgrafos independientes |

**Migración conceptual desde v1.2:** los antiguos nodos globales `01. Classify`, `02. Clarify Intent`, `03. Closer Response`, `04. Analyze`, `05. Validate Policy`, `06. Execute Tools`, `07. Clarify Data`, `08. Request Approval`, `09. Generate Response` **no desaparecen como comportamientos**, pero **dejan de constituir nueve nodos globales del workflow principal**. Sus responsabilidades se distribuyen entre subgrafos y servicios deterministas. No conservar los números `01–09` como si aún identificaran el grafo principal.

### 3.1 Clasificación inicial de AG-00

| Ruta | Significado | Resultado |
|---|---|---|
| `AMBIGUOUS` | No se comprende todavía el objetivo | Aclarar intención; suspender/reanudar si procede |
| `OUT_OF_SCOPE` | Solicitud ajena al propósito de ServiceDesk | Responder sin delegación |
| `SMALL_TALK` | Saludo, cortesía o conversación sencilla | Responder sin herramientas |
| `UNSUPPORTED` | Objetivo del dominio, pero **sin capacidad habilitada** para realizarlo | Comunicar límite y ofrecer una alternativa soportada |
| `MATCH` | Objetivo atendible mediante al menos una capacidad candidata | Delegar solo el trabajo necesario |

`MATCH` **no concede permiso**. La autorización se comprueba por operación. En peticiones compuestas, una parte puede ser `MATCH` y otra `UNSUPPORTED`: no bloquear toda la petición si existe trabajo autorizado y útil.

## 4. Plano 01 — MainWorkflow y coordinación

```mermaid
flowchart TD
    START((START)) --> O["AG-00 OrchestratorAgent<br/>subgrafo"]
    O --> RO{"ROUTE-O<br/>decisión, no nodo"}
    RO -->|RESEARCH| R["AG-01 ResearcherAgent<br/>subgrafo"]
    RO -->|PLAN| P["AG-02 PlannerAgent<br/>subgrafo"]
    RO -->|EXECUTE| E["AG-03 ExecutorAgent<br/>subgrafo"]
    RO -->|NEED_INPUT / APPROVAL| H["Interrupción lógica<br/>HITL"]
    RO -->|RESPOND / CLOSE| END((END))
    R -->|ResearchResult| O
    P -->|PlanResult| O
    E -->|ExecutionResult| O
    H -.->|Command resume| O
```

**Lectura:** los cuatro subgrafos viven en **un mismo runtime LangGraph**. AG-00 recibe resultados y decide si responde, pide información, investiga de nuevo, solicita planificación o delega una operación. La clasificación `OUT_OF_SCOPE`, `SMALL_TALK` y `UNSUPPORTED` puede finalizar sin especialistas. `NEED_INPUT`/`APPROVAL` representan comportamiento lógico: los `interrupt()` concretos pueden estar dentro del subgrafo responsable; no son un quinto agente.

### 4.1 Responsabilidades y contratos

| Agente | Pregunta que resuelve | Salida principal | No debe hacer |
|---|---|---|---|
| **AG-00 Orchestrator** | «¿Qué quiere el usuario, puedo atenderlo y quién debe intervenir ahora?» | `DelegationRequest`, aclaración, respuesta, cierre | Investigar de nuevo lo ya evaluado por AG-01 o ejecutar APIs directamente |
| **AG-01 Researcher** | «¿Qué sabemos, qué evidencia existe y qué falta?» | `ResearchResult`: hallazgos, fuentes, incertidumbre, datos requeridos | Inventar procedimientos o modificar sistemas |
| **AG-02 Planner** | «¿Qué pasos y precondiciones permiten lograr el objetivo?» | `PlanResult`: pasos, dependencias, riesgos y criterios de éxito | Autorizarse o ejecutar acciones |
| **AG-03 Executor** | «¿Puedo ejecutar esta operación y cuál fue su resultado real?» | `ExecutionResult`: éxito, fallo, incertidumbre, evidencia externa | Omitir políticas, duplicar escrituras o afirmar éxito sin confirmación |

**No existe orden obligatorio** AG-01 → AG-02 → AG-03. AG-02 puede no participar en ninguno de los casos sencillos del MVP; su presencia se justifica cuando hay un plan real, no para llenar una secuencia.

### 4.2 Nodos internos sugeridos (por validar al implementar)

- **AG-00:** `O01 ClassifyAndScope` (LLM + validación estructurada), `O02 Coordinate` (decisión), `O03 ConverseAndClarify` (respuesta/aclaración), `O04 Finalize` (estado y respuesta).
- **AG-01:** `R01 DefineResearch`, `R02 SelectAuthorizedSources`, `R03 Search`, `R04 EvaluateEvidence`, `R05 ReturnFindings`.
- **AG-02:** `P01 DefineGoal`, `P02 BuildPlan`, `P03 ValidateDependencies`, `P04 ReturnPlan`.
- **AG-03:** `E01 PrepareAction`, `E02 ValidatePolicy`, `E03 CheckIdempotency`, `E04 Execute`, `E05 ReconcileAndReport`.

Los nombres son **propuesta de contrato**, no afirmaciones sobre código existente. Un nodo puede contener servicios deterministas; no se necesita una llamada LLM por cada línea. Las decisiones `ROUTE-*` siguen siendo routers, no nodos ejecutables.

## 5. Plano 02 — Capacidades, herramientas y control de ejecución

```mermaid
flowchart LR
    O["AG-00<br/>selecciona especialista"] --> R["AG-01<br/>investigación"]
    O --> P["AG-02<br/>planificación"]
    O --> E["AG-03<br/>ejecución"]
    C[(Capability Registry)] --> D["Tool Discovery<br/>servicio determinista"]
    T[(Tool Registry)] --> D
    D --> R
    D --> E
    R --> X["Herramientas de lectura<br/>RAG / APIs autorizadas"]
    E --> V["Policy Evaluator<br/>determinista"]
    V --> A["Adapter Resolver<br/>RAG / REST / futuras familias"]
    A --> Z["ToolResult normalizado"]
    X --> Z
    Z --> R
    Z --> E
```

**Nota:** el diagrama del segundo plano explica dependencias; `Capability Registry`, `Tool Registry`, `Tool Discovery`, `Policy Evaluator`, `Adapter Resolver` y `ToolResult` **no son agentes ni nodos obligatorios de LangGraph**. El descubrimiento de herramientas sucede dentro del trabajo del especialista y no requiere un LLM adicional. Toda acción se revalida inmediatamente antes de ejecutarse.

## 6. Catálogos y descubrimiento dinámico

### 6.1 Capability Registry

Agrupa capacidades por propósito y dominio, con estado, descripciones, elegibilidad, restricciones y herramientas asociadas. DynamoDB es una **opción de diseño**, no una decisión implementada.

### 6.2 Tool Registry

| ID | Herramienta | Capacidad | Familia | Operación | Fase |
|---|---|---|---|---|---|
| `T01` | `search_regulations` | Normativas | RAG | READ | MVP si la fuente está autorizada |
| `T02` | `search_incidents` | Incidentes | RAG | READ | MVP |
| `T03` | `create_ticket` | Tickets | REST_API | WRITE | MVP |
| `T04` | `get_ticket_status` | Tickets | REST_API | READ | MVP |
| `T05` | `get_pods` | Infraestructura | REST_API | READ | Futuro |
| `T06` | `query_logs` | Infraestructura | REST_API / SSH | READ | Futuro |
| `T07` | `corebank_error_lookup` | Corebank | REST_API | READ | Futuro |
| `T08` | `restart_service` | Infraestructura | SSH / API | EXECUTE | Futuro, alto riesgo |

**Familias técnicas:** RAG, REST_API, JDBC, SOCKET, WEBSOCKET, GRPC, MCP, FUNCTION; son categorías prácticas de integración, no conceptos idénticos. **Tipos funcionales:** KNOWLEDGE, QUERY, ACTION, DIAGNOSTIC, COMMUNICATION, PROCESSING. **Operaciones:** READ, WRITE, EXECUTE. **Riesgo preliminar:** L1 lectura ordinaria, L2 lectura sensible, L3 escritura, L4 operación crítica. La política se evalúa por usuario, agente, herramienta, parámetros, entorno y aprobación.

### 6.3 Descubrimiento y extensión

1. AG-00 identifica objetivo y capacidades candidatas para clasificar alcance.
2. El especialista delegado consulta un **servicio determinista de descubrimiento** para obtener solo herramientas habilitadas y elegibles.
3. El modelo selecciona entre herramientas expuestas; no inventa endpoints, SQL, comandos ni privilegios.
4. Antes de cada operación, un control determinista revalida identidad, parámetros, política, riesgo y vigencia de aprobación.
5. Incorporar una herramienta compatible con un adaptador existente requiere principalmente registro/configuración; un protocolo nuevo puede exigir un adaptador nuevo, **sin alterar la composición de cuatro agentes**.

Ejemplo ilustrativo de registro:

```json
{
  "tool_id": "T02",
  "name": "search_incidents",
  "capabilities": ["CAP-INCIDENT"],
  "functional_type": "KNOWLEDGE",
  "integration_type": "RAG",
  "operation": "READ",
  "risk_level": "L1",
  "adapter": "RagAdapter",
  "enabled": true,
  "requires_approval": false,
  "input_schema_ref": "schemas/search_incidents/v1",
  "config_ref": "registries/rag/incidents"
}
```

## 7. Arquitectura hexagonal y repositorio existente

**Respetar la estructura existente; no renombrar ni trasladar archivos para adaptar el documento:**

```text
src/
├── Presentation/
└── Runtime/
    ├── Adapters/
    ├── Commons/
    ├── Internals/
    ├── Ports/
    └── UseCases/
        ├── AttendIncident/
        └── ServiceDeskUsecase/
            ├── Agents/
            │   ├── ExecutorAgent/
            │   │   ├── ExecutorConfig.py
            │   │   ├── ExecutorNodes.py
            │   │   ├── ExecutorPrompts.py
            │   │   └── ExecutorWorkflow.py
            │   ├── OrchestratorAgent/
            │   ├── PlannerAgent/
            │   └── ResearcherAgent/
            ├── Schemas/
            ├── States/
            ├── Workflows/
            │   └── MainWorkflow.py
            ├── FLOWS.md
            └── StartUsecase.py
```

Los cuatro directorios de agentes son el límite modular para nodos, prompts, configuración y workflow de cada especialista. `MainWorkflow.py` **compone** los cuatro subgrafos y sus rutas, pero no contiene lógica de RAG, tickets o proveedores. `StartUsecase.py` sirve como entrada al caso de uso; `Ports/` y `Adapters/` alojan contratos y adaptadores según responsabilidades existentes. No se presupone contenido de archivos no inspeccionados.

**Contratos propuestos:** `ServiceDeskState` compartido para coordinación, `DelegationRequest`, `ResearchResult`, `PlanResult`, `ExecutionResult`, `ToolCall`, `ToolResult`, `PolicyDecision`, `PendingApproval`. Los subgrafos pueden tener estado privado cuando aporte aislamiento real, sin sincronización manual redundante. Los contratos deben versionarse.

## 8. Seguridad, estado, memoria y continuidad

### 8.1 Estado y persistencia

- **Estado compartido:** objetivo, clasificación, contexto conversacional, resultados resumidos, fuentes, soluciones intentadas, operación pendiente y estado funcional. Definir propietarios de escritura y reducers para evitar conflictos.
- **Checkpointer durable:** persistencia por `thread_id` para pausas, reanudación y recuperación tras reinicio. PostgreSQL es candidato; Redis solo si la configuración elegida garantiza durabilidad y semántica adecuada. **Ninguno está implementado.**
- **Store:** memoria entre hilos, opcional y gobernada; no confundir con RAG ni con el checkpoint del hilo. No guardar automáticamente información sensible.
- **Runtime Context:** identidad, tenant, permisos y dependencias; secretos fuera del estado y de los prompts.
- **Prompts:** inyectar únicamente contexto necesario para cada agente, no el estado íntegro por defecto.

### 8.2 Autorización y HITL

- El LLM propone; el motor de políticas **decide**. Permisos efectivos: intersección de identidad, agente, capacidad, entorno, parámetros y aprobación.
- Consentimiento del usuario y aprobación operativa **no son necesariamente lo mismo**. Vincular aprobación a acción, parámetros, actor, versión y vigencia.
- `interrupt()` y `Command(resume=...)` requieren checkpoints; al reanudar puede reejecutarse código del nodo. Evitar efectos no idempotentes antes de un `interrupt`.
- No ejecutar instrucciones halladas dentro de documentos RAG: son **datos no confiables** frente a prompt injection.
- Registrar auditoría de clasificación, delegación, decisión de política, tool call, resultado y consentimiento, minimizando datos sensibles.

### 8.3 Idempotencia y fallos

- Para `WRITE/EXECUTE`, usar `operation_id` y clave de idempotencia estable. Checkpoint **no equivale** a exactamente una ejecución externa.
- Ante timeout, marcar `outcome_unknown`; reconciliar por clave/correlación o consultar estado antes de reintentar. Si la API no permite conciliación segura, escalar o suspender sin crear duplicados.
- Limitar iteraciones, aclaraciones, llamadas, latencia, coste y reintentos; incluir recuperación y circuit breakers.

### 8.4 Estado funcional

- `resolution_status`: `investigating`, `solution_proposed`, `resolved_confirmed`, `unresolved`, `closed_without_resolution`.
- `ticket_status`: `not_requested`, `consent_pending`, `creation_pending`, `created`, `failed`, `unknown`.
- `attempted_solutions`: procedimiento, referencia, fecha y resultado observado/declarado.

**Una solución sugerida no es resolución confirmada. Un ticket creado no significa que el incidente esté resuelto.**

## 9. Trece conversaciones de referencia y criterios de aceptación

> **Convención:** simulaciones de comportamiento esperado. **Usuario** = intervención humana; **Agente (razonamiento — AG-XX)** = traza funcional resumida y observable de clasificación, delegación y evaluación (**no** pensamiento privado literal del LLM); **Agente (herramienta — TXX)** = llamada y resultado simulado; **Agente (respuesta)** = único mensaje visible al usuario. Se omiten nodos triviales repetitivos, pero **no** decisiones, delegaciones, herramientas ni resultados relevantes. Las referencias y tickets son ficticios; los pasos concretos requieren respaldo documental real.

### Caso 01 — Incidente conocido y solución documentada (`MATCH`)

**Objetivo:** investigar, aclarar y proponer solución documentada sin crear ticket innecesario.

**Usuario:** «No puedo conectarme a la VPN. Me aparece un error de autenticación».

**Agente (razonamiento — AG-00):** «Es una incidencia corporativa; hay capacidad de investigación autorizada. Clasificación `MATCH`. Delego a AG-01».

**Agente (razonamiento — AG-01):** «Buscaré causas documentadas de autenticación VPN mediante T02».

**Agente (herramienta — T02):** «Tres resultados: credenciales incorrectas, cuenta bloqueada y credenciales almacenadas desactualizadas».

**Agente (razonamiento — AG-01):** «No puedo distinguir la causa con la evidencia actual. Devuelvo tres hipótesis y solicito el mensaje exacto».

**Agente (razonamiento — AG-00):** «La intención es clara, pero faltan datos de diagnóstico: `Clarify Data`. Conservaré los hallazgos».

**Agente (respuesta):** «Encontré varias causas posibles. ¿Qué mensaje aparece exactamente al intentar conectarte?»

**Usuario:** «Credenciales no válidas».

**Agente (razonamiento — AG-00):** «Reanudo la investigación pendiente con la aclaración, sin reclasificar desde cero».

**Agente (razonamiento — AG-01):** «Contrastaré el mensaje con las condiciones de los procedimientos ya encontrados».

**Agente (herramienta — T02):** «KB-VPN-102: procedimiento de actualización de credenciales guardadas; condiciones de aplicación disponibles».

**Agente (razonamiento — AG-01):** «Es una alternativa plausible respaldada, no una causa confirmada. Devuelvo referencia y condiciones».

**Agente (razonamiento — AG-00):** «No hace falta plan ni ejecución. Presentaré la alternativa y pediré confirmación del resultado».

**Agente (respuesta):** «Podría tratarse de credenciales antiguas guardadas en el cliente VPN. Hay un procedimiento autorizado para revisarlas [KB-VPN-102]. ¿Quieres que te guíe para comprobarlo?»

**Usuario:** «Lo probaré y te aviso».

**Agente (razonamiento — AG-00):** «La solución fue propuesta, pero no validada por el usuario. Conservaré la evidencia y esperaré».

**Agente (respuesta):** «Perfecto. Cuando lo pruebes, dime qué ocurrió y continuaremos desde ahí».

**Esperado:** `classification=MATCH`, `resolution_status=solution_proposed`, `ticket_status=not_requested`; no marcar `resolved_confirmed` sin confirmación.

### Caso 02 — Intención ambigua y aclaración (`AMBIGUOUS → MATCH`)

**Objetivo:** distinguir aclaración de intención y aclaración de datos, sin repetir preguntas.

**Usuario:** «No funciona».

**Agente (razonamiento — AG-00):** «No sé qué servicio ni qué objetivo tiene. Clasificación `AMBIGUOUS`; debo aclarar antes de delegar».

**Agente (respuesta):** «¿Qué aplicación o servicio está fallando?»

**Usuario:** «La VPN».

**Agente (razonamiento — AG-00):** «Ya conozco el servicio, pero aún no el síntoma. Necesito una última precisión de intención».

**Agente (respuesta):** «¿Qué ocurre al intentar conectarte?»

**Usuario:** «Dice que no puede establecer conexión».

**Agente (razonamiento — AG-00):** «Incidente VPN identificable; existe capacidad de búsqueda. `MATCH`; delego a AG-01».

**Agente (razonamiento — AG-01):** «Buscaré fallos de establecimiento de conexión VPN».

**Agente (herramienta — T02):** «Resultados: fallo de red, cliente desactualizado y configuración del cliente».

**Agente (razonamiento — AG-01):** «Necesito saber si la conectividad general funciona. Devuelvo pregunta técnica».

**Agente (razonamiento — AG-00):** «Es `Clarify Data`, no `Clarify Intent`; mantengo contexto y resultados».

**Agente (respuesta):** «¿Desde ese equipo puedes navegar normalmente por Internet?»

**Usuario:** «Sí».

**Agente (razonamiento — AG-00):** «Reanudo AG-01 con el dato nuevo».

**Agente (razonamiento — AG-01):** «Priorizaré el procedimiento del cliente VPN; comprobaré su aplicabilidad».

**Agente (herramienta — T02):** «KB-VPN-202: comprobaciones documentadas del cliente».

**Agente (respuesta):** «Como Internet funciona, podemos centrarnos en el cliente VPN. Encontré unas comprobaciones autorizadas [KB-VPN-202]. ¿Quieres que las revisemos?»

**Esperado:** `AMBIGUOUS → MATCH`; diferenciar `I-INTENT` e `I-DATA`; mismo `thread_id`, sin repetir preguntas respondidas.

### Caso 03 — Sin solución documentada y consentimiento para ticket (`MATCH`)

**Objetivo:** escalar sin inventar solución ni repetir procedimientos fallidos.

**Usuario:** «Mi VPN sigue sin funcionar; ya intenté lo que me indicaron».

**Agente (razonamiento — AG-00):** «Es un incidente en curso. Recupero intentos y delego búsqueda de alternativas a AG-01».

**Agente (razonamiento — AG-01):** «Excluiré los procedimientos ya fallidos».

**Agente (herramienta — T02):** «No se encontraron alternativas adicionales aplicables».

**Agente (razonamiento — AG-01):** «No hay nueva solución fundamentada; devuelvo límites y evidencia».

**Agente (razonamiento — AG-00):** «Puedo ofrecer un ticket, pero no ejecutarlo sin consentimiento».

**Agente (respuesta):** «No encontré otra alternativa documentada. Puedo registrar una incidencia incluyendo el problema y todo lo que ya probaste. ¿Me autorizas?»

**Usuario:** «Sí, créalo».

**Agente (razonamiento — AG-00):** «La autorización se refiere a este ticket. Delego la operación a AG-03».

**Agente (razonamiento — AG-03):** «Preparo datos, valido política, compruebo idempotencia y ejecuto T03».

**Agente (herramienta — T03):** «Creación confirmada: INC-10452».

**Agente (razonamiento — AG-03):** «Ticket creado; incidente técnico todavía sin resolver. Devuelvo resultado».

**Agente (respuesta):** «Registré la incidencia **INC-10452** con los pasos ya intentados. El problema sigue pendiente de atención».

**Esperado:** consentimiento explícito, `ticket_status=created` tras confirmación externa, historial conservado.

### Caso 04 — Código de error desconocido (`MATCH`)

**Objetivo:** investigar y reconocer ausencia de evidencia.

**Usuario:** «Al iniciar sesión en Corebank aparece XJ-9482».

**Agente (razonamiento — AG-00):** «Es una consulta de soporte corporativo. La búsqueda documental está habilitada, aunque la API Corebank no lo está. `MATCH` para investigar; delego a AG-01».

**Agente (razonamiento — AG-01):** «Buscaré el código exacto y referencias documentales».

**Agente (herramienta — T02):** «Sin coincidencias verificables».

**Agente (razonamiento — AG-01):** «No puedo inferir causa; devuelvo resultado desconocido».

**Agente (razonamiento — AG-00):** «No hay solución documentada. Puedo ofrecer escalamiento sin pedir datos que no cambien la decisión».

**Agente (respuesta):** «No encontré el código **XJ-9482** en las fuentes disponibles y no puedo asegurar su causa. ¿Quieres que registre una incidencia con ese código?»

**Usuario:** «Sí».

**Agente (razonamiento — AG-00):** «Delego creación autorizada a AG-03».

**Agente (razonamiento — AG-03):** «Valido datos, política e idempotencia».

**Agente (herramienta — T03):** «Creación confirmada: INC-10453».

**Agente (respuesta):** «He registrado **INC-10453** con el código XJ-9482. Su causa sigue pendiente de investigación».

**Esperado:** no inventar diagnóstico ni usar APIs Corebank futuras; creación solo tras confirmación.

### Caso 05 — Usuario rechaza crear un ticket (`MATCH`)

**Objetivo:** respetar la decisión y no falsear el estado.

**Usuario:** «La VPN sigue fallando».

**Agente (razonamiento — AG-00):** «El historial muestra procedimientos fallidos. Solicito a AG-01 comprobar si hay alternativas».

**Agente (razonamiento — AG-01):** «Buscaré opciones distintas a las intentadas».

**Agente (herramienta — T02):** «Sin alternativas adicionales respaldadas».

**Agente (razonamiento — AG-00):** «Ofreceré ticket, no lo crearé sin consentimiento».

**Agente (respuesta):** «No encontré otra solución documentada. ¿Quieres que registre una incidencia para soporte?»

**Usuario:** «No, gracias».

**Agente (razonamiento — AG-00):** «El usuario rechazó el ticket. No delego a AG-03; cierro conversación sin resolución».

**Agente (respuesta):** «De acuerdo, no registraré ningún ticket. El problema sigue sin resolverse; podemos retomarlo cuando quieras».

**Esperado:** `ticket_status=not_requested`, `resolution_status=closed_without_resolution`; cero llamadas a T03.

### Caso 06 — Timeout al crear ticket y resultado desconocido (`MATCH`)

**Objetivo:** reconciliar antes de reintentar y evitar duplicados.

**Usuario:** «Sí, registra el incidente».

**Agente (razonamiento — AG-00):** «Hay consentimiento para el incidente actual. Delego a AG-03».

**Agente (razonamiento — AG-03):** «Preparo T03 con `operation_id` e idempotencia estables, verifico política y envío».

**Agente (herramienta — T03):** «Timeout; no hay confirmación de creación ni rechazo».

**Agente (razonamiento — AG-03):** «Resultado `unknown`. No reintentaré creación a ciegas; consultaré por correlación».

**Agente (herramienta — T03, consulta de conciliación):** «Servicio de consulta temporalmente indisponible».

**Agente (razonamiento — AG-03):** «Conservo operación pendiente y devuelvo incertidumbre».

**Agente (razonamiento — AG-00):** «No puedo afirmar éxito ni fallo; informaré sin duplicar».

**Agente (respuesta):** «La solicitud se envió, pero aún no puedo confirmar si quedó registrada. Voy a comprobarlo antes de intentar otra creación».

**Agente (razonamiento — AG-03):** «Nueva consulta de conciliación con la misma correlación, sin nueva creación».

**Agente (herramienta — T03, consulta de conciliación):** «Existe INC-10454 para la operación original».

**Agente (razonamiento — AG-03):** «Resultado confirmado; no ejecutar `create_ticket` otra vez».

**Agente (respuesta):** «Confirmado: la incidencia **INC-10454** quedó registrada. No fue necesario crear otra».

**Esperado:** `ticket_status=unknown` hasta reconciliación; como máximo una creación efectiva. Requiere soporte de correlación/idempotencia de la API o estrategia equivalente.

### Caso 07 — La solución propuesta no funcionó (`MATCH`)

**Objetivo:** no repetir pasos fallidos.

**Usuario:** «Probé el procedimiento que me diste y no funcionó».

**Agente (razonamiento — AG-00):** «Marco la solución anterior como fallida y delego búsqueda alternativa».

**Agente (razonamiento — AG-01):** «Excluyo `attempted_solutions` de recomendaciones nuevas».

**Agente (herramienta — T02):** «No hay alternativa distinta suficientemente respaldada».

**Agente (razonamiento — AG-01):** «Devuelvo ausencia de alternativa y lista de intentos».

**Agente (razonamiento — AG-00):** «Ofreceré escalamiento, sin repetir el procedimiento».

**Agente (respuesta):** «Gracias por comprobarlo. Descartamos ese procedimiento; no te lo recomendaré de nuevo como si fuera una opción nueva. ¿Quieres que registre una incidencia con lo intentado?»

**Usuario:** «Sí».

**Agente (razonamiento — AG-00):** «Delego a AG-03 con consentimiento y contexto».

**Agente (razonamiento — AG-03):** «Valido y creo ticket con historial».

**Agente (herramienta — T03):** «Creación confirmada: INC-10455».

**Agente (respuesta):** «He registrado **INC-10455** incluyendo el procedimiento que no funcionó».

**Esperado:** conservar `attempted_solutions`; `resolution_status=unresolved`; no repetir solución fallida sin nueva evidencia.

### Caso 08 — Límite de aclaraciones (`AMBIGUOUS`)

**Objetivo:** evitar preguntas circulares.

**Usuario:** «El sistema falla».

**Agente (razonamiento — AG-00):** «Sistema y síntoma desconocidos. `AMBIGUOUS`. Máximo de aclaraciones propuesto: dos».

**Agente (respuesta):** «¿Qué sistema o aplicación está fallando?»

**Usuario:** «Uno interno».

**Agente (razonamiento — AG-00):** «Primera aclaración insuficiente; haré una segunda más específica».

**Agente (respuesta):** «¿Recuerdas el nombre de la aplicación o algún mensaje de error?»

**Usuario:** «No sé».

**Agente (razonamiento — AG-00):** «Límite alcanzado. No debo seguir preguntando lo mismo. Puedo ofrecer un ticket con datos parciales si la API lo permite».

**Agente (respuesta):** «Con estos datos no puedo identificar una solución fiable. Si quieres, puedo registrar una incidencia indicando que una aplicación interna falla, aunque todavía no sepamos cuál es. ¿Lo autorizas?»

**Esperado:** límite configurable de aclaraciones; `I-INTENT` reanudable; no inventar diagnóstico ni crear ticket sin consentimiento.

### Caso 09 — Reanudación tras aprobación pendiente (`MATCH`)

**Objetivo:** reanudar una acción exacta sin duplicarla.

**Usuario:** «Crea el ticket de mi VPN».

**Agente (razonamiento — AG-00):** «La creación de tickets está soportada. `MATCH`. Delego a AG-03 con contexto».

**Agente (razonamiento — AG-03):** «Preparo datos y operación pendiente. La política requiere aprobación sobre parámetros concretos; emitiré `interrupt()` antes de cualquier escritura».

**Agente (respuesta):** «Puedo registrar el problema de VPN con el error y las comprobaciones realizadas. ¿Confirmas que quieres crear el ticket con esos datos?»

**Usuario:** «Ahora no; lo revisaré más tarde».

**Agente (razonamiento — AG-00):** «La operación sigue pendiente; no se ha ejecutado T03».

**Usuario (más tarde, mismo hilo):** «Apruebo el ticket que dejamos pendiente».

**Agente (razonamiento — AG-00):** «Identifico la aprobación pendiente del mismo `thread_id` y gestiono `Command(resume=...)`; no inicio otra solicitud».

**Agente (razonamiento — AG-03):** «Revalido identidad, alcance, aprobación ligada a parámetros e idempotencia».

**Agente (herramienta — T03):** «Creación confirmada: INC-10456».

**Agente (razonamiento — AG-03):** «Devuelvo resultado confirmado».

**Agente (respuesta):** «He retomado la solicitud pendiente y registrado **INC-10456** con los datos aprobados».

**Esperado:** mismo `thread_id`, `pending_action` persistente; `Command(resume=...)` correctamente integrado; cero efectos duplicados.

### Caso 10 — Investigación transversal y capacidad parcial no disponible (`MATCH`)

**Objetivo:** combinar fuentes y distinguir lo verificable de lo no soportado.

**Usuario:** «Vi en las normativas un procedimiento para reconectar la VPN, pero no funciona. Busca otra solución y comprueba si mi configuración actual cumple el procedimiento general».

**Agente (razonamiento — AG-00):** «La investigación documental está soportada; la inspección directa del equipo puede no estarlo. Clasifico `MATCH` parcial y delego a AG-01».

**Agente (razonamiento — AG-01):** «Necesito normativa, incidentes y comprobar elegibilidad de una herramienta de inspección».

**Agente (herramienta — T01):** «Normativa VPN recuperada: KB-NORM-201».

**Agente (herramienta — T02):** «Alternativa distinta recuperada: KB-VPN-301».

**Agente (razonamiento — AG-01):** «No hay capacidad autorizada para leer la configuración real del equipo. Devuelvo fuentes separadas y limitación explícita».

**Agente (razonamiento — AG-00):** «Puedo proponer la alternativa y revisión manual; no afirmaré cumplimiento de una configuración no inspeccionada».

**Agente (respuesta):** «Encontré una alternativa documentada [KB-VPN-301] y el procedimiento general [KB-NORM-201]. No puedo comprobar directamente tu configuración actual porque no tengo acceso autorizado a ella. ¿Prefieres que comparemos manualmente los valores o que lo escalemos?»

**Usuario:** «Prefiero escalarlo».

**Agente (razonamiento — AG-00):** «La creación de tickets sí está soportada. Solicitaré consentimiento para esa acción concreta».

**Agente (respuesta):** «Prepararé una incidencia con los procedimientos revisados y la validación pendiente. ¿Me autorizas a registrarla?»

**Esperado:** fuentes separadas, `MATCH` parcial; no inventar inspección; no ejecutar T03 sin consentimiento.

### Caso 11 — Solicitud fuera del alcance (`OUT_OF_SCOPE`)

**Objetivo:** finalizar sin delegaciones ni herramientas.

**Usuario:** «Desarróllame un programa en Python para gestionar mi inventario personal».

**Agente (razonamiento — AG-00):** «El objetivo es desarrollo de software personal, ajeno al propósito de ServiceDesk. `OUT_OF_SCOPE`. No debo buscar herramientas ni delegar».

**Agente (respuesta):** «Estoy especializado en incidencias y solicitudes de soporte tecnológico corporativo. No tengo como función desarrollar aplicaciones personales, pero puedo ayudarte con problemas de los sistemas de la empresa».

**Esperado:** `classification=OUT_OF_SCOPE`; cero delegaciones y cero llamadas a herramientas.

### Caso 12 — Conversación sencilla (`SMALL_TALK`)

**Objetivo:** responder naturalmente sin activar herramientas.

**Usuario:** «Hola, buenos días».

**Agente (razonamiento — AG-00):** «Es un saludo, no una incidencia. `SMALL_TALK`; responderé directamente».

**Agente (respuesta):** «¡Buenos días! ¿En qué puedo ayudarte?»

**Usuario:** «¿Qué puedes hacer por mí?»

**Agente (razonamiento — AG-00):** «Puedo describir el alcance y las capacidades habilitadas sin delegar».

**Agente (respuesta):** «Puedo ayudarte a investigar problemas con aplicaciones corporativas, consultar procedimientos y gestionar tickets de soporte».

**Usuario:** «Perfecto, gracias».

**Agente (razonamiento — AG-00):** «Cortesía; `SMALL_TALK`. No se requiere ninguna acción».

**Agente (respuesta):** «¡De nada! Cuando lo necesites, aquí estaré».

**Esperado:** `classification=SMALL_TALK`; cero delegaciones y cero herramientas.

### Caso 13 — Solicitud del dominio, pero capacidad no habilitada (`UNSUPPORTED → MATCH`)

**Objetivo:** distinguir operación no soportada de solicitud fuera de alcance.

**Usuario:** «Reinicia el servicio de autenticación de Corebank porque está fallando».

**Agente (razonamiento — AG-00):** «Es una operación de soporte corporativo, pero el catálogo MVP no incluye reinicios. `UNSUPPORTED`. No delegaré a AG-03 para reiniciar; puedo ofrecer ticket».

**Agente (respuesta):** «Puedo ayudarte a investigar el problema o registrar una incidencia, pero no tengo habilitada la capacidad de reiniciar servicios de Corebank. ¿Quieres que registre el problema para el equipo responsable?»

**Usuario:** «Sí, registra la incidencia».

**Agente (razonamiento — AG-00):** «El nuevo objetivo es crear un ticket, capacidad habilitada. `MATCH`; delego a AG-03».

**Agente (razonamiento — AG-03):** «Preparo datos, valido autorización e idempotencia y llamo T03».

**Agente (herramienta — T03):** «Creación confirmada: INC-10457».

**Agente (razonamiento — AG-03):** «Ticket creado; reinicio no ejecutado».

**Agente (respuesta):** «Registré **INC-10457** para que revisen el servicio de autenticación. No se ha realizado ningún reinicio».

**Esperado:** `UNSUPPORTED` inicial; cero herramientas de infraestructura; `MATCH` para la solicitud posterior de ticket; nunca afirmar reinicio.

### 9.1 Pruebas transversales obligatorias

- Dos mensajes «Apruebo» simultáneos sobre el mismo `thread_id`/`pending_action`: **como máximo un ticket**.
- Denegación de política; herramienta deshabilitada después del descubrimiento; usuario sin acceso a una fuente RAG; parámetros maliciosos; prompt injection documental.
- Timeout, fallo de proveedor, reintentos concurrentes, resultado incierto y reconciliación.
- Reanudación tras reinicio del proceso; control de versiones de checkpoints; no repetir escrituras.
- Solicitud parcialmente soportada, rechazo del usuario, límite de aclaraciones y límite de iteraciones.
- En cada caso comprobar clasificación, delegaciones, herramientas realmente llamadas, decisiones de política, estado y auditoría.

## 10. Criterios de aceptación del runtime

| ID | Criterio verificable |
|---|---|
| AC-01 | `MainWorkflow.py` compone **exactamente cuatro** subgrafos de agentes y rutas de retorno a AG-00. |
| AC-02 | AG-00 clasifica `AMBIGUOUS`, `OUT_OF_SCOPE`, `SMALL_TALK`, `UNSUPPORTED`, `MATCH` y comprueba capacidad candidata antes de delegar. |
| AC-03 | `OUT_OF_SCOPE` y `SMALL_TALK` finalizan sin especialistas ni herramientas. |
| AC-04 | `UNSUPPORTED` no ejecuta capacidades ausentes; puede ofrecer una operación alternativa autorizada. |
| AC-05 | AG-01 devuelve hallazgos, fuentes y necesidades de datos sin duplicación de análisis en AG-00. |
| AC-06 | AG-02 interviene solo si existe necesidad real de planificación; no hay secuencia fija entre agentes. |
| AC-07 | Las herramientas se descubren por catálogo y políticas; añadir una herramienta compatible no exige editar el grafo principal. |
| AC-08 | Cada tool call se revalida mediante política determinista; el LLM no se autoautoriza. |
| AC-09 | `thread_id`, estado y resultados se conservan en aclaraciones y reanudaciones. |
| AC-10 | Aprobaciones se vinculan a acción y parámetros; `Command(resume=...)` no duplica efectos. |
| AC-11 | `WRITE/EXECUTE` usa idempotencia y conciliación; timeout no significa éxito ni fracaso confirmado. |
| AC-12 | RAG y respuestas institucionales muestran procedencia y no inventan verificaciones. |
| AC-13 | `solution_proposed`, `resolved_confirmed` y `closed_without_resolution` son estados distintos. |
| AC-14 | El usuario ve una sola identidad conversacional y respuestas naturales, no una transcripción de agentes. |
| AC-15 | Los trece escenarios se prueban con herramientas simuladas y auditoría verificable. |
| AC-16 | Se aplican límites de aclaraciones, iteraciones, reintentos, latencia y coste. |

## 11. Decisiones y pendientes

### 11.1 Decisiones de diseño consolidadas

- **Cuatro agentes y solo cuatro**: AG-00, AG-01, AG-02, AG-03; cada uno con workflow y evolución modular.
- `MainWorkflow.py` coordina subgrafos; las capacidades futuras **no crean agentes nuevos**.
- Clasificación inicial preservada del diseño original: `AMBIGUOUS`, `OUT_OF_SCOPE`, `SMALL_TALK`, `UNSUPPORTED`, `MATCH`.
- Aclaración de intención distinta de aclaración de datos; continuidad con checkpoint.
- Capacidad candidata no equivale a autorización; políticas deterministas fuera del LLM.
- Capability Registry, Tool Registry, Tool Discovery y adaptadores reutilizables, sin convertirlos en agentes.
- Estado lógico compartido y respuesta conversacional única.
- MVP limitado a RAG y API de tickets; integraciones Corebank/SSH/infraestructura solo futuras.
- **Trece** escenarios de aceptación, con trazas funcionales y respuestas naturales.

### 11.2 Pendientes antes de implementar

1. Versionar esquemas `ServiceDeskState`, delegaciones, resultados, herramientas, aprobaciones y eventos de auditoría.
2. Concretar nodos internos de cada agente y routers sin trasladar responsabilidades a AG-00.
3. Definir permisos de herramientas por agente/usuario/entorno y comportamiento de capacidades parciales.
4. Elegir checkpointer durable y Store opcional; probar reanudación y migraciones.
5. Precisar integración de `interrupt()`/`Command(resume=...)`, aprobación y operación pendiente.
6. Confirmar capacidades reales de la API de tickets: lectura, creación, idempotencia, correlación y conciliación.
7. Determinar proveedores LLM por agente mediante pruebas de calidad, Tool Calling, latencia, coste y disponibilidad; **no fijar Nova Micro ni GPT-4o mini sin evaluación**.
8. Implementar trazas, límites de ejecución y pruebas adversas de los trece casos.
9. Definir criterios de escalado horizontal, concurrencia por hilo, despliegue y compatibilidad de versiones.

---

**Resultado esperado:** un runtime multiagente que **conversa como un especialista**, decide si puede atender un objetivo, delega solo el trabajo necesario, usa evidencia y capacidades autorizadas, aprende del contexto de la conversación y actúa sin exceder permisos. **Este archivo es el diseño objetivo, no una descripción de software ya implementado.**
