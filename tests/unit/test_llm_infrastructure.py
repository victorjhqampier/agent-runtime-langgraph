import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from Domain.Entities.LlmEntity import LlmEntity
from Infrastructure.Llms.BedrockChatLlm.BedrockChatLlmStarting import BedrockChatLlmStarting
from Infrastructure.Llms.BedrockChatLlm.Commands.InvokeBedrockChatCommand import InvokeBedrockChatCommand
from Infrastructure.Llms.EntrypointChatLlm import EntrypointChatLlm
from Infrastructure.Llms.Internals.ChatLlmStrategyRegistry import ChatLlmStrategyRegistry
from Infrastructure.Llms.Internals.IChatLlmStrategy import IChatLlmStrategy
from Infrastructure.Llms.LocalChatLlm.Commands.InvokeLocalChatCommand import InvokeLocalChatCommand
from Infrastructure.Llms.LocalChatLlm.LocalChatLlmStarting import LocalChatLlmStarting
from Infrastructure.Llms.OpenAiChatLlm.Commands.InvokeOpenAiChatCommand import InvokeOpenAiChatCommand
from Infrastructure.Llms.OpenAiChatLlm.OpenAiChatLlmStarting import OpenAiChatLlmStarting
from Runtime.Adapters.ChatLlmReqAdapter import ChatLlmReqAdapter
from langchain_core.messages import AIMessage, HumanMessage


class _TestStrategy(IChatLlmStrategy):
    @property
    def provider_key(self) -> str:
        return "TEST"

    async def invoke_async(self, thread_id: str, llm: LlmEntity, request: ChatLlmReqAdapter) -> AIMessage:
        return AIMessage(content=f"{thread_id}:{llm.model_id}:{request.messages[0].content}")


class LlmInfrastructureTests(unittest.IsolatedAsyncioTestCase):
    def _request(self) -> ChatLlmReqAdapter:
        return ChatLlmReqAdapter(
            messages=[HumanMessage(content="hello")],
            config={"configurable": {"thread_id": "thread-1"}},
        )

    async def test_bedrock_strategy_caches_models_by_effective_model_configuration(self) -> None:
        strategy = InvokeBedrockChatCommand(BedrockChatLlmStarting("us-east-1"))
        llm = LlmEntity(key="TEST", provider_key="BEDROCK", model_id="provider-model")
        request = ChatLlmReqAdapter(temperature=0.0, max_tokens=100)

        with patch("Infrastructure.Llms.BedrockChatLlm.Commands.InvokeBedrockChatCommand.ChatBedrockConverse") as constructor:
            first_model = MagicMock()
            first_model.ainvoke = AsyncMock(return_value=AIMessage(content="ok"))
            second_model = MagicMock()
            second_model.ainvoke = AsyncMock(return_value=AIMessage(content="ok"))
            constructor.side_effect = [first_model, second_model]

            await strategy.invoke_async("thread-1", llm, request)
            await strategy.invoke_async("thread-1", llm, request)
            await strategy.invoke_async("thread-1", llm, request.model_copy(update={"max_tokens": 200}))

        self.assertEqual(constructor.call_count, 2)

    async def test_openai_strategy_caches_models_by_effective_model_configuration(self) -> None:
        strategy = InvokeOpenAiChatCommand(OpenAiChatLlmStarting("test-key", None, 30, 2))
        llm = LlmEntity(key="TEST", provider_key="OPENAI", model_id="provider-model")
        request = ChatLlmReqAdapter(temperature=0.0, max_tokens=100)

        with patch("Infrastructure.Llms.OpenAiChatLlm.Commands.InvokeOpenAiChatCommand.ChatOpenAI") as constructor:
            constructor.return_value.ainvoke = AsyncMock(return_value=AIMessage(content="ok"))

            await strategy.invoke_async("thread-1", llm, request)
            await strategy.invoke_async("thread-1", llm, request)

        self.assertEqual(constructor.call_count, 1)

    async def test_local_strategy_caches_models_by_effective_model_configuration(self) -> None:
        strategy = InvokeLocalChatCommand(LocalChatLlmStarting("http://localhost:11434", 30))
        llm = LlmEntity(key="TEST", provider_key="LOCAL", model_id="provider-model")
        request = ChatLlmReqAdapter(temperature=0.0, max_tokens=100)

        with patch("Infrastructure.Llms.LocalChatLlm.Commands.InvokeLocalChatCommand.ChatOllama") as constructor:
            constructor.return_value.ainvoke = AsyncMock(return_value=AIMessage(content="ok"))

            await strategy.invoke_async("thread-1", llm, request)
            await strategy.invoke_async("thread-1", llm, request)

        self.assertEqual(constructor.call_count, 1)

    async def test_entrypoint_resolves_external_configuration_by_provider_key(self) -> None:
        entrypoint = EntrypointChatLlm(ChatLlmStrategyRegistry([_TestStrategy()]))
        llm = LlmEntity(key="EXTERNAL_MODEL", provider_key="test", model_id="provider-model")

        response = await entrypoint.invoke_async("thread-1", llm, self._request())

        self.assertEqual(response.content, "thread-1:provider-model:hello")

    async def test_entrypoint_rejects_unknown_provider(self) -> None:
        entrypoint = EntrypointChatLlm(ChatLlmStrategyRegistry([_TestStrategy()]))
        llm = LlmEntity(key="UNKNOWN_MODEL", provider_key="UNKNOWN", model_id="unknown-model")

        with self.assertRaisesRegex(LookupError, "not registered"):
            await entrypoint.invoke_async("thread-1", llm, self._request())

    async def test_entrypoint_rejects_disabled_external_configuration(self) -> None:
        entrypoint = EntrypointChatLlm(ChatLlmStrategyRegistry([_TestStrategy()]))
        llm = LlmEntity(key="DISABLED_MODEL", provider_key="TEST", model_id="provider-model", enabled=False)

        with self.assertRaisesRegex(ValueError, "disabled"):
            await entrypoint.invoke_async("thread-1", llm, self._request())

    async def test_entrypoint_rejects_blank_model_id(self) -> None:
        entrypoint = EntrypointChatLlm(ChatLlmStrategyRegistry([_TestStrategy()]))
        llm = LlmEntity(key="INVALID_MODEL", provider_key="TEST", model_id=" ")

        with self.assertRaisesRegex(ValueError, "model ID is required"):
            await entrypoint.invoke_async("thread-1", llm, self._request())

    async def test_entrypoint_rejects_missing_runnable_config(self) -> None:
        entrypoint = EntrypointChatLlm(ChatLlmStrategyRegistry([_TestStrategy()]))
        llm = LlmEntity(key="MODEL", provider_key="TEST", model_id="provider-model")

        with self.assertRaisesRegex(ValueError, "RunnableConfig is required"):
            await entrypoint.invoke_async("thread-1", llm, ChatLlmReqAdapter(messages=[HumanMessage(content="hello")]))

    async def test_entrypoint_rejects_mismatched_thread_id(self) -> None:
        entrypoint = EntrypointChatLlm(ChatLlmStrategyRegistry([_TestStrategy()]))
        llm = LlmEntity(key="MODEL", provider_key="TEST", model_id="provider-model")
        request = ChatLlmReqAdapter(
            messages=[HumanMessage(content="hello")],
            config={"configurable": {"thread_id": "other-thread"}},
        )

        with self.assertRaisesRegex(ValueError, "does not match"):
            await entrypoint.invoke_async("thread-1", llm, request)

    async def test_entrypoint_rejects_blank_thread_id(self) -> None:
        entrypoint = EntrypointChatLlm(ChatLlmStrategyRegistry([_TestStrategy()]))
        llm = LlmEntity(key="MODEL", provider_key="TEST", model_id="provider-model")

        with self.assertRaisesRegex(ValueError, "thread ID is required"):
            await entrypoint.invoke_async(" ", llm, self._request())

    def test_strategy_registry_normalizes_provider_keys(self) -> None:
        registry = ChatLlmStrategyRegistry([_TestStrategy()])

        self.assertIs(registry.get(" test "), registry.get("TEST"))

    def test_strategy_registry_rejects_blank_provider_keys(self) -> None:
        class _BlankProviderStrategy(_TestStrategy):
            @property
            def provider_key(self) -> str:
                return " "

        with self.assertRaisesRegex(ValueError, "cannot be empty"):
            ChatLlmStrategyRegistry([_BlankProviderStrategy()])


if __name__ == "__main__":
    unittest.main()
