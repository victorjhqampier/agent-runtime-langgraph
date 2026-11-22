import asyncio
from threading import RLock
from typing import Any

from langchain_core.documents import Document

from Domain.Entities.RagEntity import RagEntity
from Infrastructure.Rags.Chroma.ChromaStarting import ChromaStarting
from Infrastructure.Rags.Chroma.Commands.ChromaFilterTranslator import ChromaFilterTranslator
from Infrastructure.Rags.Internals.IRagStrategy import IRagStrategy
from Infrastructure.Rags.Internals.RagErrors import RagInfrastructureError, RagProviderUnavailableError, RagQueryError, RagResourceNotFoundError, RagRetrievalTimeoutError
from Runtime.Adapters.RagReqAdapter import RagReqAdapter
from Runtime.Adapters.RagRespAdapter import RagRespAdapter


class InvokeChromaCommand(IRagStrategy):
    """Retrieves chunks from Chroma collections."""

    def __init__(self, starting: ChromaStarting) -> None:
        self._starting = starting
        self._collections: dict[tuple[str, str, str, str], Any] = {}
        self._collections_lock = RLock()
        self._filter_translator = ChromaFilterTranslator()

    @property
    def provider_key(self) -> str:
        return "CHROMA"

    def _get_collection(self, rag: RagEntity) -> Any:
        collection_name = rag.resource_key
        tenant = rag.tenant_id or self._starting.tenant
        database = self._starting.database
        persist_directory = self._starting.persist_directory or ""
        cache_key = (tenant, database, persist_directory, collection_name)
        with self._collections_lock:
            collection = self._collections.get(cache_key)
            if collection is None:
                import chromadb

                if self._starting.host:
                    client = chromadb.HttpClient(host=self._starting.host, port=self._starting.port or 8000, tenant=tenant, database=database)
                else:
                    client = chromadb.PersistentClient(path=persist_directory, tenant=tenant, database=database)
                collection = client.get_collection(name=collection_name)
                self._collections[cache_key] = collection
            return collection

    def _query(self, rag: RagEntity, request: RagReqAdapter) -> list[Document]:
        collection = self._get_collection(rag)
        result = collection.query(query_texts=[request.query], n_results=request.top_k, where=self._filter_translator.translate(request.filters))
        documents = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]
        return [
            Document(page_content=str(content), metadata={**(metadata or {}), "distance": distance})
            for content, metadata, distance in zip(documents, metadatas, distances, strict=False)
        ]

    async def retrieve_async(self, session_id: str, rag: RagEntity, request: RagReqAdapter) -> RagRespAdapter:
        attempts = max(1, self._starting.max_attempts)
        documents: list[Document] = []
        for attempt in range(attempts):
            try:
                documents = await asyncio.to_thread(self._query, rag, request)
                break
            except RagQueryError:
                raise
            except (TimeoutError, ConnectionError) as error:
                if attempt + 1 >= attempts:
                    raise RagRetrievalTimeoutError("Chroma RAG retrieval timed out") from error
                await asyncio.sleep(self._starting.retry_delay_seconds * (attempt + 1))
            except (KeyError, ValueError) as error:
                raise RagResourceNotFoundError(f"Chroma collection is unavailable: {rag.resource_key}") from error
            except RagInfrastructureError:
                raise
            except Exception as error:
                if "notfound" in error.__class__.__name__.lower() or "doesnotexist" in error.__class__.__name__.lower():
                    raise RagResourceNotFoundError(f"Chroma collection is unavailable: {rag.resource_key}") from error
                raise RagInfrastructureError("Chroma RAG retrieval failed") from error
        return RagRespAdapter(documents=documents, metadata={"provider": self.provider_key, "session_id": session_id, "rag_key": rag.key, "resource_key": rag.resource_key})
