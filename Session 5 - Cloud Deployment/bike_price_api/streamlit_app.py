import os
import joblib
import pandas as pd
import streamlit as st


st.set_page_config(page_title="Bike Price Predictor", page_icon="🏍️")
st.title("Used Bike Price Predictor")
st.write("Enter the bike listing details below to estimate its price in INR.")


@st.cache_resource
def load_model():
    """Load the trained RandomForest bike price model once and cache it."""
    model_path = os.path.join(
        os.path.dirname(__file__),
        "models",
        "bike_price_v1.joblib",
    )
    return joblib.load(model_path)


model = load_model()

age_years = st.number_input("Age (years)", min_value=0, max_value=30, value=4, step=1)
km_driven = st.number_input("Kilometers Driven", min_value=0, value=32000, step=500)
engine_cc = st.number_input("Engine CC", min_value=70, max_value=500, value=150, step=5)
owner_count = st.number_input("Owner Count", min_value=1, max_value=5, value=1, step=1)
brand_tier = st.selectbox("Brand Tier", options=[1, 2, 3], index=1)

if st.button("Predict"):
    input_data = pd.DataFrame([{
        "age_years": age_years,
        "km_driven": km_driven,
        "engine_cc": engine_cc,
        "owner_count": owner_count,
        "brand_tier": brand_tier,
    }])
    prediction = model.predict(input_data)[0]
    predicted_price_inr = round(float(prediction))
    st.metric(label="Estimated Price (INR)", value=f"₹{predicted_price_inr:,}")
