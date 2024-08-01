from langchain_core.pydantic_v1 import BaseModel, Field


# Define your desired data structure.
class Subject(BaseModel):
    """
    This is the class that holds the key values that need to be there in the final output of the LLM formatted as a json
    """
    subject: str = Field(description="the subject of the dispute letter")
    fcra_statute_reason: str = Field(description="the reason why the model decided to choose the specific statute as the highlight in the subject of the dispute letter")
    




