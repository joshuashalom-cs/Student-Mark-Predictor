
from pydantic import BaseModel, Field


class StudentInput(BaseModel):
    parental_level_of_education: str = Field(min_length=1)
    lunch: str = Field(min_length=1)
    gender: str = Field(min_length=1)
    test_preparation_course: str = Field(min_length=1)

    reading_score: int = Field(ge=0, le=100)
    writing_score: int = Field(ge=0, le=100)

    race_ethnicity: str = Field(min_length=1)

