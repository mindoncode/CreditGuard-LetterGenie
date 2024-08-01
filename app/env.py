import os


class Environment:

    def __init__(self) -> None:
        self.ACCESS_KEY = os.getenv("AWS_ACCESS_KEY_ID")
        self.SECRET_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
        self.REGION = os.getenv("REGION")

        self.BUCKET_NAME = os.getenv("BUCKET_NAME")
        self.CREDIT_REPORTS_FOLDER = os.getenv("CREDIT_REPORTS_FOLDER")
        self.DISPUTE_LETTERS_FOLDER = os.getenv("DISPUTE_LETTERS_FOLDER")

        self.STAGE = os.getenv("STAGE")
        self.VERSION = os.getenv("VERSION")

