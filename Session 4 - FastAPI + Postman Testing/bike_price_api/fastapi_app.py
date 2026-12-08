
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import joblib
import pandas as pd
import os

app = FastAPI(title="Bike Price Prediction API")

model_path = os.path.join(
    os.path.dirname(__file__),
    "models",
    "bike_price_v1.joblib"
)

model = joblib.load(model_path)


class BikeListing(BaseModel):
    age_years: float = Field(ge=0, le=30)
    km_driven: float = Field(ge=0)
    engine_cc: float = Field(ge=70, le=500)
    owner_count: int = Field(ge=1, le=5)
    brand_tier: int = Field(ge=1, le=3)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    fields = [
        str(err["loc"][-1])
        for err in exc.errors()
    ]

    return JSONResponse(
        status_code=422,
        content={
            "error": "invalid_input",
            "fields": fields
        }
    )


@app.get("/health")
def health():
    return {
        "status": "ok",
        "model_version": "v1"
    }


@app.post("/predict")
def predict(listing: BikeListing):

    input_data = pd.DataFrame([{
        "age_years": listing.age_years,
        "km_driven": listing.km_driven,
        "engine_cc": listing.engine_cc,
        "owner_count": listing.owner_count,
        "brand_tier": listing.brand_tier
    }])

    prediction = model.predict(input_data)[0]

    return {
        "predicted_price_inr": round(float(prediction)),
        "model_version": "v1"
    }
