
from fastapi.testclient import TestClient

from app.main import app
from app.database import Base, get_db
from testing.test_database import (
    test_engine,
    override_get_db
)

# Create tables in the testing database
Base.metadata.create_all(bind=test_engine)

# Tell FastAPI to use the testing database
app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


def test_homepage():
    response = client.get("/")
    assert response.status_code == 200


def test_invalid_reading_score():
    student = {
        "parental_level_of_education": "bachelor's degree",
        "lunch": "standard",
        "gender": "male",
        "test_preparation_course": "completed",
        "reading_score": 105,
        "writing_score": 85,
        "race_ethnicity": "group C"
    }

    response = client.post("/predict", json=student)
    assert response.status_code == 422


def test_invalid_writing_score():
    student = {
        "parental_level_of_education": "bachelor's degree",
        "lunch": "standard",
        "gender": "male",
        "test_preparation_course": "completed",
        "reading_score": 90,
        "writing_score": -5,
        "race_ethnicity": "group C"
    }

    response = client.post("/predict", json=student)
    assert response.status_code == 422


def test_prediction_saved():
    student = {
        "parental_level_of_education": "bachelor's degree",
        "lunch": "standard",
        "gender": "male",
        "test_preparation_course": "completed",
        "reading_score": 90,
        "writing_score": 85,
        "race_ethnicity": "group C"
    }

    response = client.post("/predict", json=student)

    assert response.status_code == 200

    result = response.json()
    assert result.get("id") is not None

    history_response = client.get("/predictions")

    assert history_response.status_code == 200

    records = history_response.json()

    assert any(
        record["id"] == result["id"]
        for record in records
    )
def test_get_prediction_by_id():
    student = {
        "parental_level_of_education": "bachelor's degree",
        "lunch": "standard",
        "gender": "male",
        "test_preparation_course": "completed",
        "reading_score": 90,
        "writing_score": 85,
        "race_ethnicity": "group C"
    }

    # First, create a prediction
    response = client.post("/predict", json=student)

    assert response.status_code == 200

    prediction_id = response.json()["id"]

    # Now retrieve that prediction using its ID
    get_response = client.get(f"/predictions/{prediction_id}")

    assert get_response.status_code == 200
    assert get_response.json()["id"] == prediction_id
