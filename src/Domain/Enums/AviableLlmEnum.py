from types import MappingProxyType

class AviableLlmEnum:
    class Jev:
        _models = MappingProxyType({
            "JEV_1_13": "JEV_1_13",
        })

        @classmethod
        def get(cls, name: str) -> str:
            return cls._models[name]

    class OpenAI:
        _models = MappingProxyType({
            "OPENAI_GPT_5_MINI": "gpt-5-mini",
        })

        @classmethod
        def get(cls, name: str) -> str:
            return cls._models[name]

    class Bedrock:
        _models = MappingProxyType({
            # Amazon
            "BEDROCK_NOVA_MICRO": "amazon.nova-micro-v1:0",
            "BEDROCK_NOVA_LITE": "amazon.nova-lite-v1:0",
            "BEDROCK_NOVA_PRO": "amazon.nova-pro-v1:0",

            # OpenAI
            "BEDROCK_GPT_OSS_20B": "openai.gpt-oss-20b-1:0",
            "BEDROCK_GPT_OSS_120B": "openai.gpt-oss-120b-1:0",

            # Anthropic
            "BEDROCK_CLAUDE_HAIKU": (
                "anthropic.claude-haiku-4-5-20251001-v1:0"
            ),
        })

        @classmethod
        def get(cls, name: str) -> str:
            return cls._models[name]