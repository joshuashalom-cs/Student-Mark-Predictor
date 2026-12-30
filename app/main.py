
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

import joblib
import pandas as pd
from pathlib import Path

from app.schemas import StudentInput
from app.database import get_db, engine, Base
from app.models import PredictionRecord


# Create FastAPI application
app = FastAPI(title="Student Performance Prediction API")

# Create database tables



# Load trained ML model
BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "Models" / "student_score_model.joblib"

model = joblib.load(MODEL_PATH)
Base.metadata.create_all(bind=engine)

# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Student Performance Prediction API is running!"
    }


# Prediction endpoint
@app.post("/predict")
def predict(student: StudentInput, db: Session = Depends(get_db)):

    input_data = pd.DataFrame([{
        "parental level of education": student.parental_level_of_education,
        "lunch": student.lunch,
        "gender": student.gender,
        "test preparation course": student.test_preparation_course,
        "reading score": student.reading_score,
        "writing score": student.writing_score,

        "race/ethnicity": student.race_ethnicity
    }])

    prediction = model.predict(input_data)

    predicted_score = round(float(prediction[0]), 2)

    # Save prediction to PostgreSQL
    record = PredictionRecord(
        parental_level_of_education=student.parental_level_of_education,
        lunch=student.lunch,
        gender=student.gender,
        test_preparation_course=student.test_preparation_course,
        reading_score=student.reading_score,
        writing_score=student.writing_score,
        race_ethnicity=student.race_ethnicity,
        predicted_math_score=predicted_score
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "id": record.id,
        "predicted_math_score": predicted_score
    }


# Get all predictions
@app.get("/predictions")
def get_all_predictions(db: Session = Depends(get_db)):

    records = db.query(PredictionRecord).all()

    return [
        {
            "id": record.id,
            "predicted_math_score": record.predicted_math_score,
            "created_at": record.created_at
        }
        for record in records
    ]


# Get one prediction by ID
@app.get("/predictions/{prediction_id}")
def get_prediction(
    prediction_id: int,
    db: Session = Depends(get_db)
):

    record = db.query(PredictionRecord).filter(
        PredictionRecord.id == prediction_id
    ).first()

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Prediction not found"
        )

    return {
        "id": record.id,
        "predicted_math_score": record.predicted_math_score,
        "created_at": record.created_at
    }



