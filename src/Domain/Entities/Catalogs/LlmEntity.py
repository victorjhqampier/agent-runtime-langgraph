"""Ejemplos de configuraciones externas de modelos de lenguaje."""

LLM_ENTITY_EXAMPLES: list[dict[str, object]] = [
    {
        "key": "BEDROCK_NOVA_MICRO",
        "provider_key": "BEDROCK",
        "model_id": "amazon.nova-micro-v1:0",
        "enabled": True,
    },
    {
        "key": "BEDROCK_NOVA_LITE",
        "provider_key": "BEDROCK",
        "model_id": "amazon.nova-lite-v1:0",
        "enabled": True,
    },
    {
        "key": "BEDROCK_NOVA_PRO",
        "provider_key": "BEDROCK",
        "model_id": "amazon.nova-pro-v1:0",
        "enabled": True,
    },
    {
        "key": "BEDROCK_GPT_OSS_20B",
        "provider_key": "BEDROCK",
        "model_id": "openai.gpt-oss-20b-1:0",
        "enabled": True,
    },
    {
        "key": "BEDROCK_GPT_OSS_120B",
        "provider_key": "BEDROCK",
        "model_id": "openai.gpt-oss-120b-1:0",
        "enabled": True,
    },
    {
        "key": "BEDROCK_CLAUDE_HAIKU",
        "provider_key": "BEDROCK",
        "model_id": "anthropic.claude-haiku-4-5-20251001-v1:0",
        "enabled": True,
    },
    {
        "key": "OPENAI_GPT_5_MINI",
        "provider_key": "OPENAI",
        "model_id": "gpt-5-mini",
        "enabled": True,
    },
    {
        "key": "LOCAL_LLAMA_3_1_8B",
        "provider_key": "LOCAL",
        "model_id": "llama3.1:8b",
        "enabled": True,
    },
    {
        "key": "LOCAL_QWEN_3_8B",
        "provider_key": "LOCAL",
        "model_id": "qwen3:8b",
        "enabled": True,
    },
]
