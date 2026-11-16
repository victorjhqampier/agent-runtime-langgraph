import boto3

class BedrockChatLlmStarting():
    def __init__(self, region_name: str) -> None:
        self.__bedrock_runtime = boto3.client("bedrock-runtime", region_name=region_name)
        self.__bedrock_agent_runtime = boto3.client("bedrock-agent-runtime", region_name=region_name)
    
    def get_runtime(self):
        return self.__bedrock_runtime
    
    def get_agent_runtime(self):
        return self.__bedrock_agent_runtime
