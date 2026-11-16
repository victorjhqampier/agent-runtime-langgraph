# Domain/AGENTS.md

Guía de desarrollo de Domain, alineada con DDD, arquitectura hexagonal e inversión de dependencias.

## 1. Alcance y principios

- Estas reglas aplican exclusivamente a `Domain/`.
- Domain representa el negocio: entidades, Value Objects, invariantes, servicios y contratos.
- Domain implementa reglas de negocio; Application orquesta los casos de uso.
- Domain debe ser independiente de frameworks, proveedores y tecnologías.
- Priorizar lenguaje ubicuo, cohesión, consistencia y simplicidad.

## 2. Dependencias arquitectónicas

```text
Presentation ─────► Application ─────► Domain
                         ▲                ▲
                         │                │
Infrastructure ──────────┴────────────────┘
```

Las flechas representan dependencias de código, no llamadas de ejecución.

**Reglas obligatorias:**
- Domain no puede depender de Application, Presentation ni Infrastructure.
- Domain puede depender de sus propios componentes y bibliotecas estándar.
- Prohibido depender de FastAPI, SQLAlchemy, LangGraph, LangChain, AWS SDK o proveedores.
- Prohibido incorporar HTTP, SQL, drivers, secretos, endpoints o configuraciones de ambiente.
- Las integraciones externas se abstraen mediante contratos y se implementan fuera de Domain.

## 3. Responsabilidades entre capas

Esta tabla delimita las responsabilidades de Domain; no regula las demás capas.

| Carpeta | Responsabilidad |
|---|---|
| `domain/entities/` | Entidades con identidad, comportamiento e invariantes. |
| `domain/valueobjects/` | Valores del negocio, preferentemente inmutables. |
| `domain/services/` | Reglas de negocio que no corresponden naturalmente a una entidad. |
| `domain/interfaces/` | Contratos necesarios directamente para ejecutar comportamientos del dominio. |
| `application/ports/` | Contratos para obtener datos o utilizar servicios externos en casos de uso. |
| `application/Usecases/` | Orquesta operaciones, invoca al dominio y coordina resultados. |

**Principio:** Application orquesta; Domain decide según reglas de negocio; Infrastructure integra.

## 4. Estructura permitida

```text
Domain/
├── AGENTS.md
├── Catalogs/
├── Containers/
├── Internals/
├── Entities/
├── Interfaces/
├── Services/
├── ValueObjects/
└── Enums/
```

- `Catalogs/`: catálogos estables con significado de negocio.
- `Containers/`: componentes core compartidos que realmente pertenezcan al dominio.
- `Internals/`: algoritmos, validadores y auxiliares internos del dominio.
- `Enums/`: estados y clasificaciones propios del negocio.
- No crear carpetas principales adicionales sin aprobación del equipo.
- Catalogs, Containers e Internals son convenciones del repositorio, no requisitos de DDD.

## 5. Entities, ValueObjects y Services

**Entities:** representan conceptos con identidad y protegen sus invariantes.

Ejemplo `Credit`:
- El importe solicitado debe ser válido y mayor que cero.
- Solo un crédito pendiente puede aprobarse.
- Las transiciones de estado deben respetar las reglas del negocio.

**ValueObjects:** representan valores sin identidad propia.

Ejemplo `Money`: importe y moneda válidos; preferentemente inmutable.

**Services:** implementan reglas que no pertenecen naturalmente a una entidad.

Ejemplo `CreditApprovalService`:
- Evalúa puntuación crediticia y existencia de deudas vencidas.
- Determina si el crédito cumple las condiciones de aprobación.
- No consulta directamente bases de datos, consume APIs ni envía notificaciones.

## 6. Interfaces del dominio

- Definir únicamente contratos consumidos directamente por entidades o servicios de Domain.
- Expresar capacidades del negocio, nunca tecnologías o proveedores.
- Utilizar entidades, Value Objects o tipos simples con significado de dominio.
- No duplicar contratos existentes en Application.
- Separar Query (lectura) y Command (modificación) cuando corresponda.
- Usar `async def` para operaciones asíncronas y respetar cancelación cooperativa.

**Ejemplo: `ActiveCreditQuery`**
- Regla: un cliente con crédito activo no puede obtener otro crédito.
- `CreditEligibilityService` necesita comprobar si existen créditos activos.
- Domain declara `ActiveCreditQuery`, sin conocer cómo se obtienen los datos.
- Infrastructure puede implementar el contrato mediante una base de datos.
- Si Application puede proporcionar previamente el dato, no es necesario crear la interfaz.

**Diferencia:** `NotificationPort` pertenece a Application si solo se utiliza
para coordinar una notificación después de aprobar el crédito.

## 7. Restricciones sobre inteligencia artificial

- Domain puede modelar `Incident`, `RiskLevel` o `ExecutionAuthorization`.
- Prohibido depender de Bedrock, OpenAI, LangGraph, LiveKit, ASR o TTS.
- Prohibido incorporar clientes tecnológicos como `IBedrockClient` o `IOpenAIClient`.
- No incorporar `LlmPort` o `KnowledgeRetrievalPort` si solo los usa Application.
- Domain modela decisiones de negocio; no administra inferencias ni agentes.

## 8. Convenciones y criterios de aceptación

- Clases PascalCase; métodos y variables snake_case; constantes UPPER_SNAKE_CASE.
- Firmas de métodos en una línea, salvo limitación técnica inevitable.
- Usar Optional únicamente cuando la ausencia tenga significado de dominio.
- Preservar invariantes al crear entidades y modificar sus estados.
- Evitar lógica técnica, modelos externos duplicados y dependencias innecesarias.
- Verificar que cada interfaz tenga un consumidor real dentro de Domain.
- Verificar separación Query/Command, concurrencia y cancelación cuando aplique.
- No introducir secretos, conexiones ni configuraciones de infraestructura.

**Regla final:** si un componente coordina un caso de uso o conoce una tecnología
externa, no pertenece a Domain. El dominio debe conservar sus reglas de negocio
aunque cambien los frameworks, bases de datos o proveedores.