from enum import Enum
import os
import boto3

class DynamoDbStartingEnum(str, Enum):
    BACKENDIA_DYNAMODB_TABLE_NAME = os.environ.get('THIS_DYNAMO_TABLE_NAME')

class AwsDynamoDB():
    def __init__(self, region_name: str) -> None:
        self.__aws_dynamodb = boto3.client("dynamodb", region_name=region_name)
    
    def get_client(self):
        return self.__aws_dynamodb