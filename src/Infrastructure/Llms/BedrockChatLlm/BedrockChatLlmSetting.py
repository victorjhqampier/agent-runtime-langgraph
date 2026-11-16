import os
from Infrastructure.Llms.BedrockChatLlm.BedrockChatLlmStarting import BedrockChatLlmStarting


class BedrockChatLlmSetting:
    @classmethod
    def create_starting(cls) -> BedrockChatLlmStarting:
        return BedrockChatLlmStarting(
            region_name=os.environ.get("AWS_REGION", "us-east-1"),
            timeout_seconds=int(os.environ.get("RUNTIME_BEDROCK_LLM_TIMEOUT_SECONDS", "30")),
            max_retries=int(os.environ.get("RUNTIME_BEDROCK_LLM_MAX_RETRIES", "2")),
        )
