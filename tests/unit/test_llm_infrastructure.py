import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from Infrastructure.Llms.BedrockChatLlm.Collections.BedrockChatLlmModelCollection import BedrockChatLlmModelCollection
from Infrastructure.Llms.BedrockChatLlm.BedrockChatLlmStarting import BedrockChatLlmStarting
from Infrastructure.Llms.BedrockChatLlm.Commands.InvokeBedrockChatCommand import InvokeBedrockChatCommand
from Infrastructure.Llms.Internals.ChatLlmModelCatalog import ChatLlmModelCatalog
from Infrastructure.Llms.Internals.ChatLlmModelDefinition import ChatLlmModelDefinition
from Infrastructure.Llms.Internals.ChatLlmStrategyRegistry import ChatLlmStrategyRegistry
from Infrastructure.Llms.EntrypointChatLlm import EntrypointChatLlm
from Infrastructure.Llms.Internals.IChatLlmStrategy import IChatLlmStrategy
from Infrastructure.Llms.LocalChatLlm.Collections.LocalChatLlmModelCollection import LocalChatLlmModelCollection
from Infrastructure.Llms.LocalChatLlm.Commands.InvokeLocalChatCommand import InvokeLocalChatCommand
from Infrastructure.Llms.LocalChatLlm.LocalChatLlmStarting import LocalChatLlmStarting
from Infrastructure.Llms.OpenAiChatLlm.Collections.OpenAiChatLlmModelCollection import OpenAiChatLlmModelCollection
from Infrastructure.Llms.OpenAiChatLlm.Commands.InvokeOpenAiChatCommand import InvokeOpenAiChatCommand
from Infrastructure.Llms.OpenAiChatLlm.OpenAiChatLlmStarting import OpenAiChatLlmStarting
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
    async def test_bedrock_strategy_caches_models_by_effective_model_configuration(self) -> None:
        strategy = InvokeBedrockChatCommand(BedrockChatLlmStarting("us-east-1"))
        definition = ChatLlmModelDefinition("TEST", "BEDROCK", "provider-model")
        request = ChatLlmReqAdapter(temperature=0.0, max_tokens=100)

        with patch("Infrastructure.Llms.BedrockChatLlm.Commands.InvokeBedrockChatCommand.ChatBedrockConverse") as constructor:
            first_model = MagicMock()
            first_model.ainvoke = AsyncMock(return_value=AIMessage(content="ok"))
            second_model = MagicMock()
            second_model.ainvoke = AsyncMock(return_value=AIMessage(content="ok"))
            constructor.side_effect = [first_model, second_model]

            await strategy.invoke_async("session", definition, request)
            await strategy.invoke_async("session", definition, request)
            await strategy.invoke_async("session", definition, request.model_copy(update={"max_tokens": 200}))

        self.assertEqual(constructor.call_count, 2)

    async def test_openai_strategy_caches_models_by_effective_model_configuration(self) -> None:
        strategy = InvokeOpenAiChatCommand(OpenAiChatLlmStarting("test-key", None, 30, 2))
        definition = ChatLlmModelDefinition("TEST", "OPENAI", "provider-model")
        request = ChatLlmReqAdapter(temperature=0.0, max_tokens=100)

        with patch("Infrastructure.Llms.OpenAiChatLlm.Commands.InvokeOpenAiChatCommand.ChatOpenAI") as constructor:
            constructor.return_value.ainvoke = AsyncMock(return_value=AIMessage(content="ok"))

            await strategy.invoke_async("session", definition, request)
            await strategy.invoke_async("session", definition, request)

        self.assertEqual(constructor.call_count, 1)

    async def test_local_strategy_caches_models_by_effective_model_configuration(self) -> None:
        strategy = InvokeLocalChatCommand(LocalChatLlmStarting("http://localhost:11434", 30))
        definition = ChatLlmModelDefinition("TEST", "LOCAL", "provider-model")
        request = ChatLlmReqAdapter(temperature=0.0, max_tokens=100)

        with patch("Infrastructure.Llms.LocalChatLlm.Commands.InvokeLocalChatCommand.ChatOllama") as constructor:
            constructor.return_value.ainvoke = AsyncMock(return_value=AIMessage(content="ok"))

            await strategy.invoke_async("session", definition, request)
            await strategy.invoke_async("session", definition, request)

        self.assertEqual(constructor.call_count, 1)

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
