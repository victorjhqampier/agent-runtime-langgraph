import unittest
from unittest.mock import MagicMock, patch

from Domain.Entities.RagEntity import RagEntity
from Infrastructure.Rags.BedrockKB.BedrockKBStarting import BedrockKBStarting
from Infrastructure.Rags.BedrockKB.Commands.InvokeBedrockKBCommand import InvokeBedrockKBCommand
from Infrastructure.Rags.BedrockKB.Commands.BedrockFilterTranslator import BedrockFilterTranslator
from Infrastructure.Rags.Chroma.Commands.ChromaFilterTranslator import ChromaFilterTranslator
from Infrastructure.Rags.Internals.RagErrors import RagQueryError
from Infrastructure.Rags.EntrypointRags import EntrypointRags
from Infrastructure.Rags.Internals.IRagStrategy import IRagStrategy
from Infrastructure.Rags.Internals.RagStrategyRegistry import RagStrategyRegistry
from Runtime.Adapters.RagReqAdapter import RagReqAdapter
from Runtime.Adapters.RagRespAdapter import RagRespAdapter


class _TestStrategy(IRagStrategy):
    @property
    def provider_key(self) -> str:
        return "TEST"

    async def retrieve_async(self, session_id: str, rag: RagEntity, request: RagReqAdapter) -> RagRespAdapter:
        return RagRespAdapter(metadata={"key": rag.key, "query": request.query})


class RagInfrastructureTests(unittest.IsolatedAsyncioTestCase):
    def test_provider_filter_translators_keep_provider_syntax_out_of_runtime(self) -> None:
        functional_filter = {"$and": [{"country": "PE"}, {"status": "approved"}]}

        self.assertEqual(
            {"andAll": [{"equals": {"key": "country", "value": "PE"}}, {"equals": {"key": "status", "value": "approved"}}]},
            BedrockFilterTranslator().translate(functional_filter),
        )
        self.assertEqual(
            {"$and": [{"country": {"$eq": "PE"}}, {"status": {"$eq": "approved"}}]},
            ChromaFilterTranslator().translate(functional_filter),
        )

    def test_filter_translators_reject_malformed_filters(self) -> None:
        with self.assertRaises(RagQueryError):
            BedrockFilterTranslator().translate({"$and": []})
        with self.assertRaises(RagQueryError):
            ChromaFilterTranslator().translate({"country": "PE", "status": "approved"})

    async def test_entrypoint_resolves_a_logical_knowledge_base_to_its_provider_strategy(self) -> None:
        rag = RagEntity(key="CREDIT_REGULATIONS", provider_key="TEST", resource_key="credit-regulations", tenant_id="tenant-001")
        entrypoint = EntrypointRags(RagStrategyRegistry([_TestStrategy()]))

        response = await entrypoint.retrieve_async("session", rag, RagReqAdapter(query="credit rules"))

        self.assertEqual("CREDIT_REGULATIONS", response.metadata["key"])

    async def test_bedrock_client_is_reused_by_region_for_dynamic_resources(self) -> None:
        client = MagicMock()
        client.retrieve.return_value = {"retrievalResults": [{"content": {"text": "evidence"}, "score": 0.9}]}
        strategy = InvokeBedrockKBCommand(BedrockKBStarting("us-east-1"))
        rag = RagEntity(key="CREDIT_REGULATIONS", provider_key="BEDROCK_KB", resource_key="kb-1", tenant_id="tenant-001")

        with patch("Infrastructure.Rags.BedrockKB.Commands.InvokeBedrockKBCommand.boto3.client", return_value=client) as client_factory:
            await strategy.retrieve_async("session", rag, RagReqAdapter(query="credit rules"))
            await strategy.retrieve_async("session", rag, RagReqAdapter(query="credit rules"))

        client_factory.assert_called_once()
        self.assertEqual(2, client.retrieve.call_count)

    async def test_entrypoint_rejects_disabled_rag_configuration(self) -> None:
        rag = RagEntity(key="CREDIT_REGULATIONS", provider_key="TEST", resource_key="credit-regulations", tenant_id="tenant-001", enabled=False)
        entrypoint = EntrypointRags(RagStrategyRegistry([_TestStrategy()]))

        with self.assertRaisesRegex(ValueError, "disabled"):
            await entrypoint.retrieve_async("session", rag, RagReqAdapter(query="credit rules"))


if __name__ == "__main__":
    unittest.main()
