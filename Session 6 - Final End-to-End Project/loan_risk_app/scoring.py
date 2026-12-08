import os
import joblib
import pandas as pd

FEATURE_COLUMNS = [
    "monthly_income_inr",
    "loan_amount_inr",
    "tenure_months",
    "credit_score",
    "existing_emi_inr",
]

_MODEL_PATH = os.path.join(os.path.dirname(__file__), "loan_model.joblib")
_MODEL = joblib.load(_MODEL_PATH)


def score_application(data):
    """Score a loan application dict and return default probability and decision."""
    if hasattr(data, "model_dump"):
        data = data.model_dump()

    row = {col: data[col] for col in FEATURE_COLUMNS}
    input_df = pd.DataFrame([row])
    prob = float(_MODEL.predict_proba(input_df)[0][1])
    default_probability = round(prob, 3)

    if default_probability < 0.30:
        decision = "Approve"
    elif default_probability < 0.60:
        decision = "Review"
    else:
        decision = "Reject"

    return {
        "default_probability": default_probability,
        "decision": decision,
    }
