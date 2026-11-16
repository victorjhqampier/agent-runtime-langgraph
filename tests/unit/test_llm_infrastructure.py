import unittest

from Infrastructure.Llms.BedrockChatLlm.Collections.BedrockChatLlmModelCollection import BedrockChatLlmModelCollection
from Infrastructure.Llms.Internals.ChatLlmModelCatalog import ChatLlmModelCatalog
from Infrastructure.Llms.Internals.ChatLlmModelDefinition import ChatLlmModelDefinition
from Infrastructure.Llms.Internals.ChatLlmStrategyRegistry import ChatLlmStrategyRegistry
from Infrastructure.Llms.EntrypointChatLlm import EntrypointChatLlm
from Infrastructure.Llms.Internals.IChatLlmStrategy import IChatLlmStrategy
from Infrastructure.Llms.LocalChatLlm.Collections.LocalChatLlmModelCollection import LocalChatLlmModelCollection
from Infrastructure.Llms.OpenAiChatLlm.Collections.OpenAiChatLlmModelCollection import OpenAiChatLlmModelCollection
from Runtime.Adapters.ChatLlmReqAdapter import ChatLlmReqAdapter
from langchain_core.messages import AIMessage, HumanMessage


class _ProviderModels:
    def list_models(self) -> list[ChatLlmModelDefinition]:
        return [ChatLlmModelDefinition("TEST_MODEL", "TEST", "provider-model-id")]


class _TestStrategy(IChatLlmStrategy):
    @property
    def provider_key(self) -> str:
        return "TEST"

    async def invoke_async(self, session_id: str, definition: ChatLlmModelDefinition, request: ChatLlmReqAdapter) -> AIMessage:
        return AIMessage(content=f"{session_id}:{definition.model_id}:{request.messages[0].content}")


class LlmInfrastructureTests(unittest.IsolatedAsyncioTestCase):
    async def test_main_catalog_exposes_the_models_declared_by_each_provider(self) -> None:
        catalog = ChatLlmModelCatalog(
            [
                BedrockChatLlmModelCollection(),
                OpenAiChatLlmModelCollection(),
                LocalChatLlmModelCollection(),
            ]
        )

        self.assertEqual(
            {"BEDROCK", "OPENAI", "LOCAL"},
            {definition.provider_key for definition in catalog.list_models()},
        )
        self.assertEqual("amazon.nova-pro-v1:0", catalog.get("BEDROCK_NOVA_PRO").model_id)
        self.assertEqual("gpt-5-mini", catalog.get("OPENAI_GPT_5_MINI").model_id)
        self.assertEqual("llama3.1:8b", catalog.get("LOCAL_LLAMA_3_1_8B").model_id)

    async def test_entrypoint_resolves_the_catalogued_provider_without_provider_conditionals(self) -> None:
        entrypoint = EntrypointChatLlm(
            ChatLlmModelCatalog([_ProviderModels()]),
            ChatLlmStrategyRegistry([_TestStrategy()]),
        )

        response = await entrypoint.invoke_async("session-1", "TEST_MODEL", ChatLlmReqAdapter(messages=[HumanMessage(content="hello")]))

        self.assertEqual(response.content, "session-1:provider-model-id:hello")

    async def test_entrypoint_rejects_unknown_model_alias(self) -> None:
        entrypoint = EntrypointChatLlm(
            ChatLlmModelCatalog([_ProviderModels()]),
            ChatLlmStrategyRegistry([_TestStrategy()]),
        )

        with self.assertRaisesRegex(LookupError, "not registered"):
            await entrypoint.invoke_async("session-1", "UNKNOWN", ChatLlmReqAdapter(messages=[HumanMessage(content="hello")]))


if __name__ == "__main__":
    unittest.main()
