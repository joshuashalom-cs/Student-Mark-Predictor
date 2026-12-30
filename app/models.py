
from sqlalchemy import Column, Integer, Float, String, DateTime
from sqlalchemy.sql import func

from app.database import Base


class PredictionRecord(Base):

    __tablename__ = "student_predictions"

    id = Column(Integer, primary_key=True, index=True)

    parental_level_of_education = Column(String, nullable=False)

    lunch = Column(String, nullable=False)

    gender = Column(String, nullable=False)

    test_preparation_course = Column(String, nullable=False)

    reading_score = Column(Integer, nullable=False)

    writing_score = Column(Integer, nullable=False)

    race_ethnicity = Column(String, nullable=False)

    predicted_math_score = Column(Float, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
 
