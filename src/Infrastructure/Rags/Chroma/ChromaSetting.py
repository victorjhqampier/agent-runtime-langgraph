import os

from Infrastructure.Rags.Chroma.ChromaStarting import ChromaStarting


class ChromaSetting:
    @classmethod
    def create_starting(cls) -> ChromaStarting:
        port = os.environ.get("RUNTIME_RAG_CHROMA_PORT")
        return ChromaStarting(
            host=os.environ.get("RUNTIME_RAG_CHROMA_HOST"),
            port=int(port) if port else None,
            persist_directory=os.environ.get("RUNTIME_RAG_CHROMA_PERSIST_DIRECTORY"),
            tenant=os.environ.get("RUNTIME_RAG_CHROMA_TENANT", "default_tenant"),
            database=os.environ.get("RUNTIME_RAG_CHROMA_DATABASE", "default_database"),
            max_attempts=int(os.environ.get("RUNTIME_RAG_CHROMA_MAX_ATTEMPTS", "3")),
            retry_delay_seconds=float(os.environ.get("RUNTIME_RAG_CHROMA_RETRY_DELAY_SECONDS", "0.2")),
        )
