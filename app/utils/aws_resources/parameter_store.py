"""
This module is used to get resources that are stored inside AWS Systems Manager -> Parameter Store
"""

import boto3

from app.env import Environment


class ParameterStoreClient:
    def __init__(self) -> None:
        self.environment = Environment()
        boto3_session = boto3.Session(
                aws_access_key_id = self.environment.ACCESS_KEY,
                aws_secret_access_key = self.environment.SECRET_KEY,
                region_name = self.environment.REGION
        )
        self.ssm_client = boto3_session.client("ssm")

    def get_ssm_parameter(self, parameter_name):
        """This function takes in the name (location) of the parameter present in Parameter Store in AWS and returns its value"""
        try:
            # Get parameter value
            response = self.ssm_client.get_parameter(Name=parameter_name, WithDecryption=True)

            # Return the parameter value
            return response["Parameter"]["Value"]

        except self.ssm_client.exceptions.ParameterNotFound:
            return f"Parameter '{parameter_name}' not found."

        except Exception as e:
            return f"An error occurred: {e}"


class OpenAIAPIKey(ParameterStoreClient):
    def __init__(self) -> None:
        super().__init__()


    def get_openai_api_key(self):
        if self.environment.STAGE == "dev":
            self.openai_api_key_location = "/aiidpro/dispute-letter/staging"
        else:
            self.openai_api_key_location = "/aiidpro/dispute-letter/production"

        key = self.get_ssm_parameter(parameter_name=self.openai_api_key_location)
        return key




