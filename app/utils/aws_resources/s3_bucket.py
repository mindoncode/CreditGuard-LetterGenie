import boto3
import json

from app.env import Environment
from app.utils.log import dispute_letter_logger


class S3Client:

    def __init__(self) -> None:
        environment = Environment()
        self.s3_client = boto3.client(
                "s3",
                aws_access_key_id = environment.ACCESS_KEY,
                aws_secret_access_key = environment.SECRET_KEY,
                region_name = environment.REGION
        )

    def list_all_files(self, bucket_name: str, folder_prefix: str, ):
        list_of_files = [ ]
        # List files in the specified folder
        try:
            response = self.s3_client.list_objects_v2(Bucket = bucket_name, Prefix = folder_prefix)
            # Check if 'Contents' key is in the response
            if 'Contents' in response:
                for obj in response[ 'Contents' ]:
                    list_of_files.append(obj[ 'Key' ])
                return list_of_files
            else:
                dispute_letter_logger.warning("No files found in the specified folder.")
                return [ ]
        except Exception as e:
            dispute_letter_logger.error(f"Error listing files: {e}")

    def get_s3_resource(self, bucket_name: str, file_key: str):
        # Access the file contents
        try:
            response = self.s3_client.get_object(Bucket = bucket_name, Key = file_key)
            file_content = response[ 'Body' ].read().decode('utf-8')  # Assuming the file is a text file
            return file_content
        except Exception as e:
            dispute_letter_logger.error(f"Error accessing file: {e}")

    def upload_file(self, file_path: str, bucket_name: str, file_data):
        # Upload the file to the specified bucket with the specified file key
        try:
            json_data = json.dumps(file_data)
            self.s3_client.put_object(
                    Bucket = bucket_name, Key = file_path, Body = json_data, ContentType = 'application/json'
            )
            dispute_letter_logger.info(f"File uploaded successfully to {bucket_name}/{file_path}")
        except Exception as e:
            dispute_letter_logger.error(f"Error uploading file: {e}")
