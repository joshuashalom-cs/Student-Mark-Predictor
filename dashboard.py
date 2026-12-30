import os
from datetime import datetime

import pandas as pd
import requests
import streamlit as st

# ------------------------------------------------------------
# Page setup
# ------------------------------------------------------------
st.set_page_config(
    page_title="Student Performance Predictor",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

try:
    API_URL = st.secrets["STUDENT_API_URL"]
except Exception:
    API_URL = os.getenv(
        "STUDENT_API_URL",
        "http://127.0.0.1:8000"
    )

API_URL = API_URL.rstrip("/")

# ------------------------------------------------------------
# Styling
# ------------------------------------------------------------
st.markdown(
    """
    <style>
      .block-container {padding-top: 2rem; padding-bottom: 3rem; max-width: 1250px;}
      .hero {padding: 1.5rem 1.7rem; border-radius: 18px;
             background: linear-gradient(120deg, #172554, #1d4ed8);
             color: white; margin-bottom: 1.2rem;}
      .hero h1 {color: white; margin: 0 0 .35rem 0; font-size: 2rem;}
      .hero p {color: #dbeafe; margin: 0;}
      div[data-testid="stMetric"] {background: #f8fafc; border: 1px solid #e2e8f0;
          padding: 14px 16px; border-radius: 14px;}
      .small-muted {color: #64748b; font-size: .9rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------
# API helpers
# ------------------------------------------------------------
def api_health():
    try:
        response = requests.get(f"{API_URL}/", timeout=3)
        response.raise_for_status()
        return True, response.json()
    except requests.RequestException as exc:
        return False, str(exc)


def fetch_history():
    response = requests.get(f"{API_URL}/predictions", timeout=10)
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, list):
        raise ValueError("The /predictions endpoint did not return a list.")
    return data


def submit_prediction(payload):
    response = requests.post(
        f"{API_URL}/predict", json=payload, timeout=30
    )
    if not response.ok:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        raise RuntimeError(f"API returned {response.status_code}: {detail}")
    return response.json()


# ------------------------------------------------------------
# Sidebar
# ------------------------------------------------------------
with st.sidebar:
    st.title("🎓 Student Predictor")
    st.caption("Machine Learning · FastAPI · PostgreSQL")
    st.divider()
    st.markdown("**Backend connection**")
    st.code(API_URL, language=None)
    online, health_info = api_health()
    if online:
        st.success("FastAPI is online")
    else:
        st.error("FastAPI is offline")
        st.caption("Start your FastAPI app and refresh this page.")
    st.divider()
    st.caption("The dashboard sends student details to your existing FastAPI API. Predictions are stored by the API in PostgreSQL.")

# ------------------------------------------------------------
# Header
# ------------------------------------------------------------
st.markdown(
    """
    <style>
    /* Prediction box */
    div[data-testid="stMetric"] {
        background-color: #ffffff !important;
        border: 2px solid #2563eb !important;
        padding: 18px !important;
        border-radius: 14px !important;
    }

    /* Metric title */
    div[data-testid="stMetricLabel"],
    div[data-testid="stMetricLabel"] p,
    div[data-testid="stMetricLabel"] span {
        color: #111827 !important;
        font-weight: 700 !important;
    }

    /* Metric number */
    div[data-testid="stMetricValue"],
    div[data-testid="stMetricValue"] div,
    div[data-testid="stMetricValue"] p {
        color: #111827 !important;
        font-size: 32px !important;
        font-weight: 700 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Load history for summary metrics and charts.
history = []
history_error = None
if online:
    try:
        history = fetch_history()
    except (requests.RequestException, ValueError) as exc:
        history_error = str(exc)

history_df = pd.DataFrame(history)

# ------------------------------------------------------------
# Summary metrics
# ------------------------------------------------------------
count = len(history_df)
if count and "predicted_math_score" in history_df.columns:
    average_prediction = pd.to_numeric(
        history_df["predicted_math_score"], errors="coerce"
    ).mean()
    highest_prediction = pd.to_numeric(
        history_df["predicted_math_score"], errors="coerce"
    ).max()
else:
    average_prediction = None
    highest_prediction = None

m1, m2, m3 = st.columns(3)
m1.metric("Saved predictions", f"{count:,}")
m2.metric(
    "Average predicted score",
    f"{average_prediction:.2f}" if pd.notna(average_prediction) else "—",
)
m3.metric(
    "Highest predicted score",
    f"{highest_prediction:.2f}" if pd.notna(highest_prediction) else "—",
)

if history_error:
    st.warning(f"Could not load prediction history: {history_error}")

st.divider()

# ------------------------------------------------------------
# Main tabs
# ------------------------------------------------------------
predict_tab, history_tab, about_tab = st.tabs(
    ["✨ Make a prediction", "📚 Prediction history", "ℹ️ About"]
)

with predict_tab:
    st.subheader("Student information")
    st.write("Enter the student's details below. All score inputs must be between 0 and 100.")

    with st.form("prediction_form", clear_on_submit=False):
        left, right = st.columns(2, gap="large")

        with left:
            gender = st.selectbox("Gender", ["female", "male"])
            race_ethnicity = st.selectbox(
                "Race / ethnicity",
                ["group A", "group B", "group C", "group D", "group E"],
            )
            parental_education = st.selectbox(
                "Parental level of education",
                [
                    "some high school",
                    "high school",
                    "some college",
                    "associate's degree",
                    "bachelor's degree",
                    "master's degree",
                ],
            )
            lunch = st.selectbox("Lunch", ["standard", "free/reduced"])

        with right:
            test_preparation = st.selectbox(
                "Test preparation course", ["none", "completed"]
            )
            reading_score = st.number_input(
                "Reading score", min_value=0.0, max_value=100.0, value=75.0, step=1.0
            )
            writing_score = st.number_input(
                "Writing score", min_value=0.0, max_value=100.0, value=80.0, step=1.0
            )

        submitted = st.form_submit_button(
            "Predict mathematics score", type="primary", use_container_width=True
        )

    if submitted:
        if not online:
            st.error("FastAPI is not running. Start the API before requesting a prediction.")
        else:
            # These keys match the StudentInput Pydantic model in the uploaded notebook.
            payload = {
                "parental_level_of_education": parental_education,
                "lunch": lunch,
                "gender": gender,
                "test_preparation_course": test_preparation,
                "reading_score": reading_score,
                "writing_score": writing_score,
                "race_ethnicity": race_ethnicity,
            }
            with st.spinner("Sending student details to the ML model..."):
                try:
                    result = submit_prediction(payload)
                    score = result.get("predicted_math_score")
                    prediction_id = result.get("id")
                    st.success(result.get("message", "Prediction completed and saved."))
                    result_col1, result_col2 = st.columns(2)
                    result_col1.metric(
                        "Predicted mathematics score",
                        f"{float(score):.2f}" if score is not None else "Not returned",
                    )
                    result_col2.metric(
                        "Saved prediction ID",
                        str(prediction_id) if prediction_id is not None else "Not returned",
                    )
                    st.caption("The API handles saving this prediction to PostgreSQL.")
                    st.session_state["last_prediction"] = result
                    st.rerun()
                except (requests.RequestException, RuntimeError, TypeError, ValueError) as exc:
                    st.error(f"Prediction could not be completed: {exc}")

    if "last_prediction" in st.session_state and not submitted:
        last = st.session_state["last_prediction"]
        if last.get("id") is not None:
            st.info(f"Most recent saved prediction ID: {last['id']}")

with history_tab:
    st.subheader("Saved student predictions")
    if st.button("🔄 Refresh history", key="refresh_history"):
        st.rerun()

    if not online:
        st.info("Start FastAPI to view records saved in PostgreSQL.")
    elif history_error:
        st.error(history_error)
    elif history_df.empty:
        st.info("There are no saved predictions yet. Make your first prediction in the other tab.")
    else:
        if "created_at" in history_df.columns:
            history_df["created_at"] = pd.to_datetime(
                history_df["created_at"], errors="coerce"
            )
        if "predicted_math_score" in history_df.columns:
            history_df["predicted_math_score"] = pd.to_numeric(
                history_df["predicted_math_score"], errors="coerce"
            )

        search = st.text_input("Search records", placeholder="Search by education, gender, or lunch...")
        shown_df = history_df.copy()
        if search:
            text_columns = shown_df.select_dtypes(include="object").columns
            mask = pd.Series(False, index=shown_df.index)
            for column in text_columns:
                mask |= shown_df[column].astype(str).str.contains(
                    search, case=False, na=False
                )
            shown_df = shown_df[mask]

        preferred_columns = [
            "id", "gender", "race_ethnicity", "parental_level_of_education",
            "lunch", "test_preparation_course", "reading_score",
            "writing_score", "predicted_math_score", "created_at",
        ]
        display_columns = [c for c in preferred_columns if c in shown_df.columns]
        st.dataframe(
            shown_df[display_columns],
            use_container_width=True,
            hide_index=True,
        )

        if "predicted_math_score" in shown_df.columns and not shown_df.empty:
            st.subheader("Predicted score distribution")
            chart_data = shown_df["predicted_math_score"].dropna()
            if not chart_data.empty:
                st.bar_chart(chart_data.reset_index(drop=True))

with about_tab:
    st.subheader("How this application works")
    st.markdown(
        """
        1. You enter student information in this dashboard.
        2. Streamlit sends the information to the FastAPI `POST /predict` endpoint.
        3. FastAPI passes the information through your saved preprocessing and ML pipeline.
        4. FastAPI saves the input details and predicted score in PostgreSQL.
        5. The dashboard displays the result and reads saved records from `GET /predictions`.

        **This dashboard does not train the model.** It uses the model already loaded by your FastAPI application.
        """
    )
    st.code("GET /\nPOST /predict\nGET /predictions\nGET /predictions/{prediction_id}", language="text")
    st.caption("API response and database field names are based on the notebook you uploaded.")

st.divider()
st.caption("Student Performance Predictor · Streamlit frontend connected to your FastAPI backend")
