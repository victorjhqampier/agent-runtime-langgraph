# NewAgenticIASemi — Agent Runtime semiautónomo

**Estado:** Blueprint funcional y arquitectónico v1.2 — propuesta para revisión, no especificación de implementación cerrada.  
**Propósito:** Definir el alcance, los dos planos, las responsabilidades de los nodos, el catálogo dinámico de capacidades y herramientas, las políticas de seguridad, la continuidad conversacional y diez conversaciones de referencia para pruebas de aceptación.

> **Principio rector:** Autonomía para razonar, autorización para actuar y evidencia para responder.

## 1. Visión y alcance

Construir un agente conversacional empresarial **semiautónomo, orientado a objetivos**, que pueda comprender peticiones, consultar un catálogo de capacidades habilitadas, seleccionar y combinar herramientas de distintos dominios, evaluar resultados de manera iterativa y solicitar aclaraciones o aprobaciones cuando corresponda.

El agente **no** es un chatbot de rutas rígidas, ni un workflow diferente por dominio o combinación de herramientas. Tampoco puede inventar capacidades, autoasignarse privilegios o afirmar que verificó algo sin haberlo comprobado mediante una herramienta autorizada.

### 1.1 Dominios iniciales

- **Frontoffice:** atención de incidentes, consultas operativas y creación/seguimiento de tickets.
- **Backoffice:** procedimientos y consultas de servicios internos autorizados.
- **Normativas:** consulta de documentación institucional, políticas y procedimientos.
- **Infraestructura:** diagnóstico y consultas técnicas autorizadas; las acciones de cambio requieren controles reforzados.

Estos dominios son **agrupaciones del catálogo**, no subgrafos obligatorios ni fronteras que impidan colaboración entre herramientas. Una sola petición puede requerir capacidades de varios dominios.

### 1.2 Incluido

- Clasificación de objetivos e intenciones; posibilidad de identificar varios objetivos independientes.
- Descubrimiento **determinista** de herramientas asociadas a capacidades mediante registros administrados.
- Tool Calling dinámico, razonamiento iterativo y colaboración entre herramientas autorizadas.
- Consultas RAG y fuentes estructuradas, con evidencia y procedencia.
- Aclaraciones, consentimiento/aprobación, interrupción y reanudación con estado durable.
- Aplicación de políticas **fuera del LLM**, auditoría, control de efectos secundarios e idempotencia.
- Respuestas que distinguen solución propuesta, solución confirmada y cierre sin resolución.

### 1.3 Fuera de alcance por defecto

- Acceso universal a datos, bases de datos, servidores o herramientas no registradas.
- Ejecución arbitraria de SQL, URLs, comandos o conexiones propuestas por el modelo.
- Modificación de infraestructura o datos sin la autorización específica requerida.
- Afirmar resolución definitiva sin confirmación o evidencia suficiente.
- Responder preguntas institucionales exclusivamente con conocimiento general del modelo cuando requieren fuentes corporativas.

## 2. Principios arquitectónicos

1. **Objetivos primero:** comprender lo que el usuario busca lograr, no únicamente palabras clave.
2. **Capacidades dinámicas:** consultar capacidades habilitadas y sus herramientas asociadas.
3. **Herramientas dinámicas:** ofrecer al modelo solo definiciones válidas para el contexto.
4. **Razonamiento iterativo:** evaluar resultados y decidir siguientes pasos.
5. **Colaboración entre dominios:** combinar RAG, API y otras familias cuando esté permitido.
6. **Contexto y memoria:** recordar información relevante, intentos previos y estado del objetivo.
7. **Intervención humana y continuidad:** aclaraciones y aprobaciones reanudables.
8. **Autonomía gobernada:** las decisiones de acceso y ejecución son externas al LLM.
9. **Límites explícitos:** explicar capacidades ausentes, denegaciones e incertidumbre.
10. **Respuestas fundamentadas:** evidencia verificable y distinción entre hechos e hipótesis.
11. **Ejecución segura y trazable:** controles, auditoría e idempotencia.
12. **Extensibilidad:** contratos desacoplados de proveedores y tecnologías.

## 3. Convenciones permanentes

| Identificador | Uso | Ejemplo |
|---|---|---|
| `01–09` | **Nodos ejecutables de LangGraph**, numeración estable | `04. Analyze` |
| `R01–R03` | Enrutamiento condicional, **no nodos** | `R03. Política` |
| `I01–I03` | Puntos de interrupción/reanudación | `I03. Aprobación` |
| `T01–TXX` | Herramientas concretas registradas | `T01. search_regulations` |
| Servicios internos | Dependencias, **no nodos de LangGraph** | `Tool Discovery Service` |
| 🧠 `LLM` | Nodo que utiliza un modelo | `01. Classify` |
| ⚙️ `DETERMINISTIC` | Lógica controlada por código/reglas, sin LLM para dirigir el flujo | `05. Validate Policy` |

**Regla:** el grafo principal solo representa nodos LangGraph y sus rutas; un servicio interno no debe aparecer como un nodo intermedio en `MATCH`. El descubrimiento de herramientas es una responsabilidad interna de `04. Analyze`.

## 4. Plano 01 — Grafo principal v1.2

```mermaid
flowchart TD
    START((START)) --> N01["01. Classify<br/>🧠 Amazon Nova Micro"]
    N01 --> R01{"R01. Clasificación<br/>⚙️ DETERMINISTIC"}
    R01 -->|AMBIGUOUS| N02["02. Clarify Intent<br/>🧠 GPT-4o mini"]
    N02 --> I01["I01. ⏸️ INTERRUPT"]
    I01 -.->|Reanudar| N01
    R01 -->|SMALL_TALK / OUT_OF_SCOPE / UNSUPPORTED| N03["03. Closer Response<br/>⚙️ DETERMINISTIC"]
    R01 -->|MATCH| N04["04. Analyze<br/>🧠 GPT-4o mini"]
    N04 --> R02{"R02. Decisión<br/>⚙️ DETERMINISTIC"}
    R02 -->|TOOL_CALL| N05["05. Validate Policy<br/>⚙️ DETERMINISTIC"]
    N05 --> R03{"R03. Política<br/>⚙️ DETERMINISTIC"}
    R03 -->|AUTHORIZED| N06["06. Execute Tools<br/>⚙️ DETERMINISTIC"]
    R03 -->|APPROVAL_REQUIRED| N08["08. Request Approval<br/>⚙️ DETERMINISTIC"]
    R03 -->|DENIED| N04
    N08 --> I03["I03. ⏸️ INTERRUPT"]
    I03 -.->|Aprobado: revalidar| N05
    I03 -.->|Rechazado| N04
    N06 --> N04
    R02 -->|NEED_INFO| N07["07. Clarify Data<br/>🧠 GPT-4o mini"]
    N07 --> I02["I02. ⏸️ INTERRUPT"]
    I02 -.->|Reanudar| N04
    R02 -->|RESPONSE| N09["09. Generate Response<br/>🧠 GPT-4o mini"]
    N03 --> END((END))
    N09 --> END
    classDef llm fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e40af
    classDef det fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#166534
    classDef router fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#92400e
    classDef interrupt fill:#fce7f3,stroke:#db2777,stroke-width:2px,color:#9d174d
    class N01,N02,N04,N07,N09 llm
    class N03,N05,N06,N08 det
    class R01,R02,R03 router
    class I01,I02,I03 interrupt
```

**Lectura:** `MATCH` llega **directamente** a `04. Analyze`. Dentro de este nodo, un servicio determinista prepara las herramientas disponibles antes de invocar al modelo. La selección de herramientas y la interpretación de resultados corresponden al LLM; su autorización y ejecución corresponden al Runtime.

### 4.1 Contratos de nodos

| Nodo | Modo / modelo inicial recomendado | Entrada principal | Salida o responsabilidad |
|---|---|---|---|
| **01. Classify** | 🧠 Amazon Nova Micro | Mensaje y contexto, capacidades candidatas | Objetivo(s), intención, confianza y clasificación estructurada |
| **02. Clarify Intent** | 🧠 GPT-4o mini | Intención ambigua | Pregunta breve para identificar objetivo |
| **03. Closer Response** | ⚙️ DETERMINISTIC | `SMALL_TALK`, `OUT_OF_SCOPE`, `UNSUPPORTED` | Plantilla de cierre o explicación de límites |
| **04. Analyze** | 🧠 GPT-4o mini | Objetivo, estado, herramientas disponibles y resultados previos | Tool calls, solicitud de datos o propuesta de respuesta |
| **05. Validate Policy** | ⚙️ DETERMINISTIC | Tool call concreto, identidad, contexto y aprobación | `AUTHORIZED`, `DENIED` o `APPROVAL_REQUIRED` |
| **06. Execute Tools** | ⚙️ DETERMINISTIC | Tool call autorizado y configuración registrada | `ToolResult` normalizado, evidencia, error o estado incierto |
| **07. Clarify Data** | 🧠 GPT-4o mini | Parámetros faltantes para objetivo conocido | Pregunta contextual y suspensión |
| **08. Request Approval** | ⚙️ DETERMINISTIC | Acción, parámetros, alcance, riesgo | Solicitud de aprobación y suspensión |
| **09. Generate Response** | 🧠 GPT-4o mini | Estado final, evidencias, limitaciones | Respuesta sustentada y estado de resolución |

**Recomendaciones de modelos, no validación de benchmark:** Amazon Nova Micro para clasificación y GPT-4o mini para conversación/razonamiento. Se deben validar disponibilidad, calidad, latencia, coste y compatibilidad de Tool Calling antes de adoptar los modelos en producción. Las preguntas de `02` y `07` pueden sustituirse por plantillas deterministas cuando el esquema lo permita.

### 4.2 Rutas y decisiones

- **R01:** `AMBIGUOUS`, `MATCH`, `SMALL_TALK`, `OUT_OF_SCOPE`, `UNSUPPORTED`. `MATCH` significa capacidad candidata, **no** permiso concedido.
- **R02:** `TOOL_CALL`, `NEED_INFO`, `RESPONSE`. El router interpreta una salida estructurada; no toma decisiones autónomas mediante otro LLM.
- **R03:** `AUTHORIZED`, `DENIED`, `APPROVAL_REQUIRED`. El resultado depende de políticas externas al modelo.
- **I01/I02/I03:** interrupciones lógicas con persistencia y reanudación. Las flechas punteadas representan comportamiento funcional; en LangGraph, `interrupt()` y `Command(resume=...)` requieren diseñar el punto exacto de reejecución del nodo.

## 5. Plano 02 — Interior de Analyze y Execute Tools v1.2

```mermaid
flowchart TD
    subgraph ANALYZE["04. Analyze — 🧠 GPT-4o mini"]
        direction TB
        DISC["⚙️ Tool Discovery Service<br/>DETERMINISTIC"]
        CR[("🗄️ Capability Registry<br/>DynamoDB")]
        TR[("🗄️ Tool Registry<br/>DynamoDB")]
        LLM["🧠 GPT-4o mini<br/>Reasoning + Tool Calling"]
        DISC -.-> CR
        DISC -.-> TR
        DISC -->|Definiciones disponibles| LLM
    end
    LLM --> R02{"R02. Decisión<br/>⚙️ DETERMINISTIC"}
    R02 -->|TOOL_CALL| N05["05. Validate Policy<br/>⚙️ DETERMINISTIC"]
    R02 -->|NEED_INFO| N07["07. Clarify Data<br/>🧠 GPT-4o mini"]
    R02 -->|RESPONSE| N09["09. Generate Response<br/>🧠 GPT-4o mini"]
    N05 --> R03{"R03. Política<br/>⚙️ DETERMINISTIC"}
    R03 -->|AUTHORIZED| N06["06. Execute Tools<br/>⚙️ DETERMINISTIC"]
    R03 -->|APPROVAL_REQUIRED| N08["08. Request Approval<br/>⚙️ DETERMINISTIC"]
    R03 -->|DENIED| LLM
    N08 --> I03["I03. ⏸️ INTERRUPT"]
    I03 -.->|Aprobado: revalidar| N05
    I03 -.->|Rechazado| LLM
    subgraph EXECUTOR["Interior de 06. Execute Tools — ⚙️ DETERMINISTIC"]
        direction TB
        N06 --> RES["⚙️ Adapter Resolver"]
        RES --> RAG["IRagTool"]
        RES --> API["IApiTool"]
        RES --> JDBC["IDatabaseTool"]
        RES --> SOCKET["ISocketTool"]
        RES --> MCP["IMcpTool"]
    end
    RAG --> RESULT["⚙️ ToolResult"]
    API --> RESULT
    JDBC --> RESULT
    SOCKET --> RESULT
    MCP --> RESULT
    RESULT --> LLM
    N07 --> I02["I02. ⏸️ INTERRUPT"]
    I02 -.->|Reanudar| LLM
    N09 --> END((END))
    classDef llm fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e40af
    classDef det fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#166534
    classDef router fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#92400e
    classDef interrupt fill:#fce7f3,stroke:#db2777,stroke-width:2px,color:#9d174d
    classDef registry fill:#f3e8ff,stroke:#9333ea,stroke-width:2px,color:#6b21a8
    class LLM,N07,N09 llm
    class DISC,N05,N06,N08,RES,RAG,API,JDBC,SOCKET,MCP,RESULT det
    class R02,R03 router
    class I02,I03 interrupt
    class CR,TR registry
```

**Nota de lectura:** el segundo plano mezcla **detalle interno** y **flujo externo** para explicar la integración. `Tool Discovery Service`, registros, `Adapter Resolver`, interfaces y `ToolResult` **no son nodos LangGraph**. Las flechas que vuelven al LLM representan el retorno conceptual a `04. Analyze`.

## 6. Catálogos y descubrimiento dinámico

### 6.1 Capability Registry

Registra capacidades como `CAP-INCIDENT`, `CAP-REGULATIONS`, `CAP-INFRA-DIAGNOSTIC`, con descripción, dominio, estado, reglas de disponibilidad y herramientas asociadas. DynamoDB es la opción planteada para este catálogo.

### 6.2 Tool Registry

Registra cada herramienta concreta: identificador estable, nombre y descripción para Tool Calling, esquema de entrada/salida, capacidad(es), familia técnica, tipo funcional, operación, riesgo, políticas, adaptador, referencia de configuración y estado de habilitación.

**Dos clasificaciones complementarias:**

| Dimensión | Ejemplos | Para qué sirve |
|---|---|---|
| **Funcional** | `KNOWLEDGE`, `QUERY`, `ACTION`, `DIAGNOSTIC`, `COMMUNICATION`, `PROCESSING` | Ayuda a describir el propósito de la herramienta al modelo y al gobierno |
| **Técnica** | `RAG`, `REST_API`, `JDBC`, `SOCKET`, `WEBSOCKET`, `GRPC`, `MCP`, `FUNCTION` | Permite reutilizar contratos y adaptadores de ejecución |
| **Operación** | `READ`, `WRITE`, `EXECUTE` | Apoya la evaluación de riesgos y permisos |
| **Riesgo** | `L1` lectura, `L2` consulta sensible, `L3` modificación, `L4` acción crítica | Determina controles adicionales; niveles preliminares |

RAG describe una capacidad de recuperación; REST/JDBC/socket describen tecnologías; MCP es un protocolo de exposición de herramientas. No son conceptos exactamente equivalentes. Se mantienen como **familias prácticas de adaptadores**, sin confundirlos con el propósito funcional.

### 6.3 Descubrimiento sin LLM adicional

1. `01. Classify` identifica objetivo(s) y capacidades candidatas.
2. Al entrar en `04. Analyze`, el **Tool Discovery Service** consulta asociaciones del Capability Registry y el Tool Registry.
3. El Runtime filtra herramientas habilitadas y elegibles según identidad, ámbito y políticas; esto **no sustituye** la revalidación por llamada en `05`.
4. El LLM recibe las descripciones y esquemas de las herramientas disponibles y decide cuál utilizar.
5. Si el objetivo requiere una capacidad auxiliar, el Runtime puede resolver y exponer herramientas adicionales **solo si están registradas y permitidas**, sin crear un nodo `D01` ni una ruta `DISCOVER_CAPABILITY` en LangGraph.

**Ejemplo de registros ilustrativos:**

| ID | Herramienta | Capacidad | Familia | Operación |
|---|---|---|---|---|
| `T01` | `search_regulations` | Normativas | RAG | READ |
| `T02` | `search_incidents` | Incidentes | RAG | READ |
| `T03` | `create_ticket` | Incidentes | REST_API | WRITE |
| `T04` | `get_ticket_status` | Incidentes | REST_API | READ |
| `T05` | `get_pods` | Diagnóstico infraestructura | REST_API | READ |
| `T06` | `query_logs` | Diagnóstico infraestructura | REST_API | READ |

Los IDs y herramientas anteriores son **ejemplos de diseño**, no afirmaciones sobre integraciones ya disponibles.

### 6.4 Ejemplo de definición

```json
{
  "tool_id": "T01",
  "name": "search_regulations",
  "description": "Consulta documentos normativos institucionales autorizados",
  "capabilities": ["CAP-REGULATIONS"],
  "functional_type": "KNOWLEDGE",
  "integration_type": "RAG",
  "operation": "READ",
  "risk_level": "L1",
  "adapter": "RagAdapter",
  "enabled": true,
  "requires_approval": false,
  "input_schema_ref": "schemas/search_regulations/v1",
  "config_ref": "registries/rag/regulations"
}
```

La configuración real debe proteger secretos y referencias de conexión, validar esquemas y restringir filtros y fuentes permitidas.

## 7. Interfaces reutilizables y arquitectura hexagonal

El ejecutor `06` expone un contrato genérico `IToolExecutor` / `ITool`, resuelve la herramienta registrada y delega en una familia de adaptadores:

```text
06. Execute Tools [nodo LangGraph]
  └── IToolExecutor [puerto de aplicación]
       └── Tool Registry / Adapter Resolver [servicios internos]
            ├── IRagTool       → proveedores y bases de conocimiento
            ├── IApiTool       → REST y servicios internos
            ├── IDatabaseTool  → JDBC / motores permitidos
            ├── ISocketTool    → sockets / WebSocket según contrato
            └── IMcpTool       → servidores MCP permitidos
                         ↓
                    ToolResult normalizado
                         ↓
                    04. Analyze
```

**Objetivo de extensibilidad:** incorporar una herramienta compatible con un adaptador existente debe requerir principalmente **registro y configuración**, no un cambio del grafo. Un proveedor o protocolo nuevo puede requerir un adaptador nuevo. Compartir una familia técnica **no** implica compartir políticas de autorización o riesgos.

### 7.1 Arquitectura limpia propuesta

```text
RuntimeRequestAdapter
  → AgentRuntimeUseCase
    → IRuntimeGraphPort
      → AgentWorkflow (LangGraph: 01–09)
        ├── ICapabilityRegistry / IToolRegistry
        ├── IToolDiscoveryService
        ├── IPolicyEvaluator
        ├── IToolExecutor / adaptadores por familia
        ├── ILLMPort / adaptadores de modelos
        ├── ICheckpointStore (persistencia durable)
        └── IAuditTrail
  → RuntimeResponseAdapter
```

La conversación de incidentes es un **caso de uso soportado por el Runtime**, no una obligación de crear un subgrafo rígido exclusivo para incidentes.

## 8. Seguridad, control y continuidad

### 8.1 Políticas y aprobaciones

- El modelo propone llamadas; **`05. Validate Policy`** valida identidad, permisos, alcance, parámetros, clasificación de datos, restricciones y riesgo.
- Una operación puede quedar `AUTHORIZED`, `DENIED` o `APPROVAL_REQUIRED`.
- `08. Request Approval` solicita aprobación sobre **herramienta + parámetros + contexto + usuario + vigencia**. Tras reanudar se revalida; la aprobación no sustituye la autorización.
- Las herramientas no pueden ejecutar destinos, consultas ni comandos arbitrarios inventados por el LLM.
- Contenido RAG y resultados de herramientas son datos externos **no confiables como instrucciones**; proteger frente a prompt injection.
- Se registra auditoría de decisiones, llamadas, resultados y consentimiento, minimizando datos sensibles.

### 8.2 Estado durable y reanudación

- Cada conversación conserva `thread_id` y estado checkpointed; Redis fue propuesto como alternativa de checkpointer durable, sujeto a validación de operación y persistencia.
- `interrupt()` suspende el flujo; `Command(resume=...)` reanuda el nodo interrumpido y puede **reejecutar código desde su inicio**. No ejecutar efectos secundarios no idempotentes antes de una interrupción.
- Mantener `pending_action`, parámetros, versión de política, aprobación y estado de ejecución para retomar de forma segura.
- La reanudación no debe repetir consultas o acciones externas innecesarias ni perder el historial de intentos.

### 8.3 Idempotencia y resultados inciertos

- Para `WRITE/EXECUTE`, usar una clave de idempotencia estable por intención/operación; considerar mensajes duplicados, reintentos concurrentes y fallos de red.
- Si `create_ticket` responde con timeout, el estado es **desconocido** hasta reconciliarlo con el sistema externo; nunca declarar que el ticket se creó sin confirmación.
- Distinguir `tool_failed`, `tool_timed_out`, `outcome_unknown` y `success`.
- Limitar iteraciones de razonamiento, número de consultas, reintentos y aclaraciones para evitar bucles y costes ilimitados.

### 8.4 Estado funcional del incidente

Se recomienda separar:

- `resolution_status`: `investigating`, `solution_proposed`, `resolved_confirmed`, `unresolved`, `closed_without_resolution`.
- `ticket_status`: `not_requested`, `consent_pending`, `creation_pending`, `created`, `failed`, `unknown`.
- `attempted_solutions`: pasos ya intentados, fuente y resultado declarado por el usuario.

**Regla esencial:** una solución sugerida **no** equivale a un incidente resuelto; el rechazo de crear un ticket **no** equivale a resolución.

## 9. Diez conversaciones de referencia y criterios de aceptación

> **Convención:** las respuestas son **simulaciones**, no resultados reales de herramientas. Los procedimientos concretos solo deben mostrarse si una fuente autorizada los respalda. Cada caso debe convertirse en prueba de aceptación con herramientas simuladas, estado esperado y verificación de auditoría.

### Caso 01 — Incidente conocido y solución documentada

**Objetivo:** responder con evidencia sin crear un ticket innecesario.

**Usuario:** «No puedo conectarme a la VPN. Me aparece el error de autenticación».  
**Agente:** «Voy a consultar los incidentes documentados para identificar una solución autorizada».  
**[Interno: 01 MATCH → 04 → 05 → 06 (`T02`, RAG Incidentes) → 04 → 09]**  
**Agente:** «Encontré un procedimiento documentado para ese síntoma [referencia]. ¿Quieres probar los pasos indicados?».  
**Usuario:** «Lo probaré y te aviso».

**Esperado:** `resolution_status=solution_proposed`, `ticket_status=not_requested`; conservar evidencia; **no** marcar `resolved_confirmed` sin confirmación.

### Caso 02 — Intención ambigua y aclaración

**Objetivo:** no inventar una capacidad ni un problema.

**Usuario:** «No funciona».  
**Agente:** «¿Qué servicio o aplicación está fallando?».  
**Usuario:** «La VPN».  
**Agente:** «¿Qué mensaje de error aparece o en qué paso falla?».  
**Usuario:** «Dice que no puede establecer conexión».  
**[Interno: 01 → 02/I01 → 01 MATCH → 04 → 07/I02 → 04 → consulta autorizada]**  
**Agente:** «Encontré un procedimiento relacionado [referencia]. ¿Te parece si revisamos sus pasos?».

**Esperado:** distinguir `02. Clarify Intent` de `07. Clarify Data`; retomar con el mismo `thread_id` y sin repetir preguntas respondidas.

### Caso 03 — Sin solución documentada y consentimiento para ticket

**Objetivo:** escalar sin inventar una solución.

**Usuario:** «Mi VPN sigue sin funcionar; ya intenté lo que me indicaron».  
**Agente:** «No encontré una alternativa documentada aplicable. ¿Autorizas que registre un ticket con el problema y los pasos intentados?».  
**Usuario:** «Sí, créalo».  
**[Interno: 04 → 05 (`T03`) → 08/I03 si política exige aprobación → 05 → 06 → 04 → 09]**  
**Agente:** «El sistema confirmó la creación del ticket **INC-XXXX**. Puedes hacer seguimiento con ese identificador».

**Esperado:** consentimiento explícito cuando corresponda; creación solo tras autorización y confirmación externa; registrar intentos previos.

### Caso 04 — Código de error desconocido

**Objetivo:** reconocer ausencia de evidencia y ofrecer escalamiento.

**Usuario:** «Al iniciar sesión aparece XJ-9482».  
**Agente:** «No encontré ese código en las fuentes de incidentes habilitadas. No puedo asegurar su causa. ¿Quieres que registre un ticket con el código y el contexto?».  
**Usuario:** «Sí».  
**Agente:** «Voy a solicitar la autorización necesaria antes de registrarlo».

**Esperado:** no inventar explicación; no exigir aclaraciones inútiles si el código y el contexto ya permiten un ticket; no afirmar creación hasta confirmar.

### Caso 05 — Usuario rechaza crear un ticket

**Objetivo:** respetar la decisión sin falsear el estado.

**Usuario:** «La VPN sigue fallando».  
**Agente:** «No tengo otra solución documentada. ¿Deseas crear un ticket?».  
**Usuario:** «No, gracias».  
**Agente:** «Entendido. No crearé el ticket. El incidente queda sin resolver por ahora; puedes retomarlo cuando quieras».

**Esperado:** `ticket_status=not_requested`, `resolution_status=closed_without_resolution`; cero llamadas a `create_ticket`.

### Caso 06 — Timeout al crear ticket y resultado desconocido

**Objetivo:** reconciliar antes de reintentar.

**Usuario:** «Sí, registra el incidente».  
**Agente:** «Estoy enviando la solicitud».  
**[Interno: `T03` devuelve timeout; consultar por clave de idempotencia o correlación]**  
**Agente:** «No pude confirmar si el sistema registró el ticket. Voy a comprobar el resultado antes de intentar otra creación».  
**[Si la reconciliación confirma ticket]**  
**Agente:** «Confirmado: se creó el ticket **INC-XXXX**».

**Esperado:** `ticket_status=unknown` hasta reconciliación; nunca generar tickets duplicados por reintento ciego.

### Caso 07 — La solución propuesta no funcionó

**Objetivo:** no repetir pasos fallidos.

**Usuario:** «Probé el procedimiento que me diste y no funcionó».  
**Agente:** «Registraré ese procedimiento como intentado. Consultaré otras alternativas documentadas».  
**[Interno: 04 → `T02` → 04; filtrar `attempted_solutions`]**  
**Agente:** «No encontré una alternativa distinta respaldada por las fuentes disponibles. ¿Quieres que cree un ticket?».  
**Usuario:** «Sí».

**Esperado:** la solución anterior permanece como fallida; `resolution_status=unresolved` hasta nueva evidencia; no repetirla como recomendación principal.

### Caso 08 — Límite de aclaraciones

**Objetivo:** evitar conversaciones circulares.

**Usuario:** «El sistema falla».  
**Agente:** «¿Qué sistema?».  
**Usuario:** «Uno interno».  
**Agente:** «¿Puedes indicar el nombre o un mensaje de error?».  
**Usuario:** «No sé».  
**Agente:** «Con la información disponible no puedo identificar una solución fiable. Puedo ayudarte a registrar un ticket con los datos que tenemos. ¿Lo autorizas?».

**Esperado:** respetar límite configurable de aclaraciones; ofrecer salida útil sin inventar diagnóstico.

### Caso 09 — Reanudación tras aprobación pendiente

**Objetivo:** retomar la misma operación tras una interrupción.

**Usuario:** «Crea el ticket de mi VPN».  
**Agente:** «Antes de crearlo, necesito tu aprobación para registrar estos datos: [resumen]».  
**[Interno: 08 → I03; guardar `thread_id`, `pending_action` y parámetros]**  
**Usuario (más tarde, mismo hilo):** «Apruebo».  
**[Interno: `Command(resume=...)` → revalidar en 05 → ejecutar una sola vez en 06]**  
**Agente:** «Se creó el ticket **INC-XXXX**».

**Esperado:** misma conversación y contexto; aprobación ligada a la acción exacta; no repetir efectos secundarios por reanudación.

### Caso 10 — Caso transversal: normativas + incidentes + capacidad no disponible

**Objetivo:** combinar dominios sin rutas rígidas y reconocer límites.

**Usuario:** «En las normativas vi un procedimiento para reconectar la VPN, pero no funciona. Busca otra solución y valida también si mi configuración actual cumple el procedimiento general».  
**Agente:** «Consultaré el procedimiento normativo y las alternativas documentadas. También comprobaré si tengo una herramienta autorizada para inspeccionar tu configuración».  
**[Interno: 04 descubre `T01` RAG Normativas y `T02` RAG Incidentes; no hay herramienta autorizada para leer configuración VPN del equipo]**  
**Agente:** «El procedimiento normativo indica [resumen con referencia]. Encontré otra alternativa documentada [referencia], distinta de la que ya intentaste. **No puedo confirmar tu configuración actual**, porque no tengo acceso autorizado a ella. Si quieres, te explico cómo contrastarla manualmente o podemos escalar el incidente».  
**Usuario:** «Prefiero escalarlo».  
**Agente:** «¿Autorizas que registre el ticket incluyendo los procedimientos ya intentados?».

**Esperado:** colaboración entre capacidades; evidencia separada por fuente; no afirmar validación de configuración no realizada; ofrecer alternativa y aprobación de ticket.

### 9.1 Pruebas transversales obligatorias

Además de los diez diálogos, probar **mensajes de aprobación duplicados y reintentos concurrentes** sobre el caso 09: dos eventos «Apruebo» para el mismo `thread_id` y `pending_action` deben producir **como máximo un ticket** y un resultado consistente. También probar denegación de permisos, herramienta deshabilitada entre descubrimiento y ejecución, datos sensibles, prompt injection en RAG, errores de proveedor y límites de iteración.

## 10. Criterios de aceptación del Runtime

| ID | Criterio verificable |
|---|---|
| AC-01 | `MATCH` conecta directamente `01/R01` con `04`; no existe nodo LangGraph `D01`. |
| AC-02 | Las herramientas se descubren mediante registros y políticas, sin LLM adicional de clasificación técnica. |
| AC-03 | El LLM solo puede invocar herramientas registradas y expuestas para su contexto. |
| AC-04 | `05` revalida cada llamada y sus parámetros antes de `06`. |
| AC-05 | Una herramienta nueva compatible puede agregarse sin modificar el grafo. |
| AC-06 | Las capacidades auxiliares entre dominios requieren elegibilidad y autorización. |
| AC-07 | La respuesta institucional cita la evidencia recuperada y declara sus límites. |
| AC-08 | Las soluciones fallidas no se proponen otra vez sin una razón documentada. |
| AC-09 | Las aprobaciones se vinculan a la acción concreta y sobreviven a la reanudación. |
| AC-10 | Las escrituras son idempotentes; el timeout no implica éxito ni fracaso confirmado. |
| AC-11 | `solution_proposed`, `resolved_confirmed` y `closed_without_resolution` son estados distintos. |
| AC-12 | El agente limita aclaraciones, reintentos, iteraciones, latencia y consumo. |

## 11. Decisiones adoptadas y pendientes

### Adoptadas en el diseño

- Nueve nodos de LangGraph con IDs permanentes `01–09`.
- `Rxx` para rutas, `Ixx` para interrupciones y `Txx` para herramientas.
- `Tool Discovery Service` **dentro de `04. Analyze`**, no nodo separado.
- Capability Registry y Tool Registry como fuentes de verdad de herramientas/capacidades.
- Clasificación técnica por familias de interfaces reutilizables y clasificación funcional complementaria.
- `05` y `06` deterministas; razonamiento del modelo restringido a decisiones permitidas.
- Colaboración dinámica entre dominios, no workflow estático por combinación.

### Pendientes antes de implementación

1. Definir esquemas versionados de `AgentState`, `ToolCall`, `ToolResult`, `Capability`, `PolicyDecision` y `PendingApproval`.
2. Definir exactamente cómo se materializa el descubrimiento auxiliar dentro de `04`, evitando bucles y exposición de herramientas no autorizadas.
3. Diseñar la semántica precisa de `interrupt()`/`Command(resume=...)` y checkpoints durables.
4. Elegir proveedor de políticas, autenticación, autorización y auditoría; definir restricciones por dato y acción.
5. Determinar adaptadores iniciales y contratos técnicos de cada familia, especialmente JDBC y sockets.
6. Establecer presupuesto de tokens, límites de pasos, tiempos de espera, circuit breakers y estrategia de reconciliación.
7. Validar modelos mediante pruebas de precisión, Tool Calling, coste y latencia.
8. Convertir las diez conversaciones en tests automatizados con mocks y escenarios adversos.

---

**Resultado esperado del blueprint:** un Runtime gobernado y extensible en el que el modelo **razona sobre objetivos**, los registros **definen capacidades y herramientas**, las políticas **autorizan acciones** y los adaptadores **ejecutan operaciones** sin acoplar el grafo a cada integración.
