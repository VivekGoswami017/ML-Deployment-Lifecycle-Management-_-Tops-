# FinTrust Capital — Loan Risk Scoring App (`loan_risk_app`)

End-to-end loan default risk prediction project for **FinTrust Capital** (synthetic NBFC dataset), combining offline model training, reusable scoring logic, a FastAPI scoring service, and a dual-mode Streamlit UI.

## Live Demo (Streamlit Community Cloud)

- URL: `<ADD_STREAMLIT_CLOUD_URL_HERE>`

## Test Applications & Results (`loan_model.joblib`)

| `monthly_income_inr` | `loan_amount_inr` | `tenure_months` | `credit_score` | `existing_emi_inr` | Default Probability | Decision |
| --- | --- | --- | --- | --- | --- | --- |
| 120000 | 200000 | 36 | 780 | 5000 | 0.064 | Approve |
| 55000 | 250000 | 36 | 580 | 12000 | 0.397 | Review |
| 22000 | 400000 | 12 | 450 | 9000 | 0.957 | Reject |

## Project Steps (Training to Deployment)

1. **Data Generation & Model Training (`loan_risk_training.ipynb`)**
   - Generated 4,000 synthetic loan applications using `np.random.default_rng(42)` with `monthly_income_inr`, `loan_amount_inr`, `tenure_months`, `credit_score`, and `existing_emi_inr`.
   - Computed default probability from debt-to-income `ratio` and `credit_score`, sampled binary `defaulted`, and trained `RandomForestClassifier(n_estimators=100, max_depth=6, class_weight="balanced", random_state=42)` on an 80/20 stratified split (test accuracy: `0.79`).
   - Saved the trained classifier as `loan_model.joblib`.

2. **Scoring Module & FastAPI Service (`scoring.py`, `api.py`)**
   - `scoring.py` loads `loan_model.joblib` once and exposes `score_application(data)` returning `default_probability` (3 decimals) and `decision` (`Approve` < 0.30, `Review` 0.30–0.599, `Reject` >= 0.60).
   - `api.py` wraps `score_application` in a Pydantic-validated `POST /score` endpoint (`uvicorn api:app --port 8000`).

3. **Streamlit UI (`app.py`)**
   - Provides a `st.form` with the five application inputs and displays `st.success` (`Approve`), `st.warning` (`Review`), or `st.error` (`Reject`) alongside the probability.
   - When `API_URL` is set, calls `POST {API_URL}/score` via `requests.post`; otherwise calls `score_application` directly.

4. **Cloud Deployment (`requirements.txt` & Streamlit Community Cloud)**
   - Pushed `scoring.py`, `app.py`, `api.py`, `loan_model.joblib`, `requirements.txt` (without `fastapi` or `uvicorn`), and `README.md` to the public `loan_risk_app` GitHub repository.
   - Deployed `app.py` on Streamlit Community Cloud (free tier), where `API_URL` is unset so the app scores directly via `scoring.py`.
