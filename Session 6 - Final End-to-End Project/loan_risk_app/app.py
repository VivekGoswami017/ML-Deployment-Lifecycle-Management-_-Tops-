import os
import requests
import streamlit as st

from scoring import score_application

st.set_page_config(page_title="FinTrust Capital — Loan Risk", page_icon="🏦")
st.title("FinTrust Capital — Loan Risk Scorer")
st.write("Enter loan application details to evaluate default risk and lending decision.")

with st.form("loan_application_form"):
    monthly_income_inr = st.number_input(
        "Monthly Income (INR)", min_value=1000, max_value=1000000, value=120000, step=1000
    )
    loan_amount_inr = st.number_input(
        "Loan Amount (INR)", min_value=1000, max_value=5000000, value=200000, step=5000
    )
    tenure_months = st.selectbox(
        "Tenure (months)", options=[12, 24, 36, 48, 60], index=2
    )
    credit_score = st.number_input(
        "Credit Score", min_value=300, max_value=900, value=780, step=10
    )
    existing_emi_inr = st.number_input(
        "Existing EMI (INR)", min_value=0, max_value=500000, value=5000, step=500
    )
    submitted = st.form_submit_button("Score Application")

if submitted:
    payload = {
        "monthly_income_inr": monthly_income_inr,
        "loan_amount_inr": loan_amount_inr,
        "tenure_months": tenure_months,
        "credit_score": credit_score,
        "existing_emi_inr": existing_emi_inr,
    }

    api_url = os.environ.get("API_URL")
    if api_url:
        endpoint = f"{api_url.rstrip('/')}/score"
        response = requests.post(endpoint, json=payload, timeout=10)
        response.raise_for_status()
        result = response.json()
        mode_label = f"API ({endpoint})"
    else:
        result = score_application(payload)
        mode_label = "Direct (scoring.py)"

    decision = result["decision"]
    probability = result["default_probability"]
    message = f"Decision: **{decision}** | Default Probability: **{probability:.3f}** ({mode_label})"

    if decision == "Approve":
        st.success(message)
    elif decision == "Review":
        st.warning(message)
    else:
        st.error(message)
