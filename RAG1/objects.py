from pydantic import BaseModel, Field

class Answer(BaseModel):
    answer: str = Field(description="Answer grounded only in retrieved Oracle Procurement documentation")
