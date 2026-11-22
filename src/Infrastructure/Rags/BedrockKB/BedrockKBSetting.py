import os

from Infrastructure.Rags.BedrockKB.BedrockKBStarting import BedrockKBStarting


class BedrockKBSetting:
    @classmethod
    def create_starting(cls) -> BedrockKBStarting:
        return BedrockKBStarting(
            region_name=os.environ.get("AWS_REGION", "us-east-1"),
            connect_timeout_seconds=int(os.environ.get("RUNTIME_RAG_BEDROCK_CONNECT_TIMEOUT_SECONDS", "5")),
            read_timeout_seconds=int(os.environ.get("RUNTIME_RAG_BEDROCK_READ_TIMEOUT_SECONDS", "30")),
            max_attempts=int(os.environ.get("RUNTIME_RAG_BEDROCK_MAX_ATTEMPTS", "3")),
            max_pool_connections=int(os.environ.get("RUNTIME_RAG_BEDROCK_MAX_POOL_CONNECTIONS", "50")),
        )
