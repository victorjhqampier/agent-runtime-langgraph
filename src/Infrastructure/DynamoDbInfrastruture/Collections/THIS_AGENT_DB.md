# THIS_AGENT_DB

Modelo de configuración del comportamiento permitido del agente. La fuente de datos de ejemplo es `local_db.py`. `local_db.sql` no forma parte del flujo de mantenimiento de esta configuración.

## Decisiones

- El agente no administra usuarios: recibe perfiles confiables desde autenticación.
- `profiles.segment` limita la audiencia de capabilities; los grants determinan cuáles puede usar cada perfil.
- `agent_capabilities` representa tipos de atención de negocio, no operaciones técnicas.
- `response_policy` guía la respuesta para una capability, pero no concede permisos ni controla transiciones LangGraph.
- Las tools son operaciones técnicas. Crear un ticket no es una capability de negocio: puede ser una tool dentro del workflow de atención de un incidente.
- Los subagentes, skills y modelos son configuración para actores ya definidos por el workflow; la base no crea ni ejecuta nodos.
- No se almacenan secretos, solo referencias externas cuando corresponda.

## Entidades

| Variable | Qué representa | Ejemplo |
|---|---|---|
| `profiles` | Perfiles externos con un segmento | `IT_TEAM`, `BACKOFFICE` |
| `agent_capabilities` | Atención de negocio y política de respuesta | `FAQS_BACKOFFICE_INCIDENTS` |
| `skills` | Instrucciones de trabajo para subagentes | `RESEARCHER_EVIDENCE_DISCIPLINE` |
| `subagents` | Actores del workflow existentes | `RESEARCHER`, `EXECUTOR` |
| `connection_types` | Clases de integración | `RAG`, `API`, `MCP` |
| `connections` | Instancias configuradas de esas clases | `BEDROCK_KB_SERVICEDESK` |
| `tools` | Operaciones técnicas gobernadas | `SERVICEDESK_CREATE_TICKET` |
| `llm_providers` | Proveedores y configuración de acceso | `AWS_BEDROCK`, `OPENAI` |
| `llm_models` | Modelos concretos de proveedor | `BEDROCK_NOVA_PRO` |

## Relaciones muchos-a-muchos

Las relaciones usan un nombre uniforme `origen_to_destino`: se leen como “el origen se relaciona con el destino”. Cada elemento guarda los IDs de ambos extremos y los atributos propios de la relación.

| Variable | Lectura sencilla | Campos de referencia |
|---|---|---|
| `profile_to_capability` | perfil → capabilities permitidas | `id_profile`, `id_capability` |
| `capability_to_tool` | atención de negocio → tools que pueden apoyarla | `id_capability`, `id_tool` |
| `subagent_to_tool` | subagente → tools que puede recibir | `id_sub_agent`, `id_tool` |
| `subagent_to_skill` | subagente → skills que utiliza | `id_sub_agent`, `id_skill` |
| `subagent_to_model` | subagente → modelos y orden de preferencia | `id_sub_agent`, `id_model` |

## Diagrama

```text
profiles ──< profile_to_capability >── agent_capabilities ──< capability_to_tool >── tools ──> connections ──> connection_types
                                                                                       ↑
subagents ──< subagent_to_tool >───────────────────────────────────────────────────────┘
    │
    ├──< subagent_to_skill >── skills
    └──< subagent_to_model >── llm_models ──> llm_providers
```

```text
IT_TEAM (BACKOFFICE)
  → profile_to_capability
  → FAQS_BACKOFFICE_INCIDENTS
  → capability_to_tool
  → SEARCH_SERVICEDESK_KNOWLEDGE
  → subagent_to_tool
  → RESEARCHER
```

## Resolución de atención y tools

1. Presentation entrega `profile_keys[]` confiables.
2. Se resuelven perfiles habilitados y sus segmentos.
3. Se filtran capabilities habilitadas cuyo segmento coincide y que tienen relación habilitada en `profile_to_capability`.
4. El clasificador puede ayudar a seleccionar entre esas capabilities elegibles; no puede ampliar el conjunto autorizado.
5. Se aplican `response_policy` y skills pertinentes como instrucciones; la política fija del Runtime conserva autoridad sobre autorización y transiciones.
6. Las tools se obtienen por la intersección de `capability_to_tool` y `subagent_to_tool`, y solo se entregan al nodo/subagente autorizado.
7. `NO_CAPABILITY_SUPPORT` es fallback de respuesta, no autoriza tools.

## Convenciones de claves

- En las listas de relación, los IDs deben existir en sus entidades referenciadas.
- `id_connection_type` refiere a `connection_types`; `id_connection` refiere a `connections`.
- `segment` es un único valor (`FRONTOFFICE` o `BACKOFFICE`); vacío significa alcance compartido si el caso lo requiere.
- `is_fallback` distingue la capability de reserva; no se usa un grant normal para concederla.
- Crear ticket es una tool de `EXECUTOR`; su disponibilidad depende del contexto de incidente, del workflow y de las relaciones de autorización, no de una capability `CREATE_TICKET`.

## Mantenimiento

- Editar ejemplos y relaciones en `local_db.py`.
- Mantener esta documentación y el diagrama alineados con esos nombres y significados.
- No mantener `local_db.sql` como copia de este catálogo.
