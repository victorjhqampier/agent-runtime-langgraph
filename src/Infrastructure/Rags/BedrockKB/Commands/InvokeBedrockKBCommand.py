import asyncio
from threading import RLock
from typing import Any

import boto3
from botocore.config import Config
from langchain_core.documents import Document
from botocore.exceptions import ClientError, ConnectTimeoutError, ReadTimeoutError

from Domain.Entities.RagEntity import RagEntity
from Infrastructure.Rags.BedrockKB.BedrockKBStarting import BedrockKBStarting
from Infrastructure.Rags.BedrockKB.Commands.BedrockFilterTranslator import BedrockFilterTranslator
from Infrastructure.Rags.Internals.RagErrors import RagInfrastructureError, RagProviderUnavailableError, RagQueryError, RagResourceNotFoundError, RagRetrievalTimeoutError
from Infrastructure.Rags.Internals.IRagStrategy import IRagStrategy
from Runtime.Adapters.RagReqAdapter import RagReqAdapter
from Runtime.Adapters.RagRespAdapter import RagRespAdapter


class InvokeBedrockKBCommand(IRagStrategy):
    """Retrieves chunks from Amazon Bedrock Knowledge Bases."""

    def __init__(self, starting: BedrockKBStarting) -> None:
        self._starting = starting
        self._clients: dict[str, Any] = {}
        self._clients_lock = RLock()
        self._filter_translator = BedrockFilterTranslator()

    @property
    def provider_key(self) -> str:
        return "BEDROCK_KB"

    def _get_client(self, region_name: str) -> Any:
        with self._clients_lock:
            client = self._clients.get(region_name)
            if client is None:
                config = Config(
                    connect_timeout=self._starting.connect_timeout_seconds,
                    read_timeout=self._starting.read_timeout_seconds,
                    retries={"mode": "adaptive", "max_attempts": self._starting.max_attempts},
                    max_pool_connections=self._starting.max_pool_connections,
                )
                client = boto3.client("bedrock-agent-runtime", region_name=region_name, config=config)
                self._clients[region_name] = client
            return client

    @staticmethod
    def _to_document(result: dict[str, Any]) -> Document:
        content = result.get("content") or {}
        location = result.get("location") or {}
        metadata = dict(result.get("metadata") or {})
        metadata["score"] = result.get("score")
        metadata["location"] = location
        return Document(page_content=str(content.get("text", "")), metadata=metadata)

    def _retrieve(self, rag: RagEntity, request: RagReqAdapter) -> list[Document]:
        client = self._get_client(self._starting.region_name)
        translated_filters = self._filter_translator.translate(request.filters)
        response = client.retrieve(
            knowledgeBaseId=rag.resource_key,
            retrievalQuery={"text": request.query},
            retrievalConfiguration={
                "vectorSearchConfiguration": {
                    "numberOfResults": request.top_k,
                    **({"filter": translated_filters} if translated_filters else {}),
                }
            },
        )
        return [self._to_document(result) for result in response.get("retrievalResults", [])]

    async def retrieve_async(self, session_id: str, rag: RagEntity, request: RagReqAdapter) -> RagRespAdapter:
        try:
            documents = await asyncio.to_thread(self._retrieve, rag, request)
        except RagQueryError:
            raise
        except (ConnectTimeoutError, ReadTimeoutError, TimeoutError) as error:
            raise RagRetrievalTimeoutError("Bedrock RAG retrieval timed out") from error
        except ClientError as error:
            code = str(error.response.get("Error", {}).get("Code", ""))
            if code in {"ResourceNotFoundException", "ValidationException"}:
                raise RagResourceNotFoundError(f"Bedrock Knowledge Base is unavailable: {rag.resource_key}") from error
            if code in {"ThrottlingException", "ServiceUnavailableException", "InternalServerException"}:
                raise RagProviderUnavailableError("Bedrock RAG provider is temporarily unavailable") from error
            raise RagInfrastructureError("Bedrock RAG retrieval failed") from error
        return RagRespAdapter(documents=documents, metadata={"provider": self.provider_key, "session_id": session_id, "rag_key": rag.key, "resource_key": rag.resource_key})
