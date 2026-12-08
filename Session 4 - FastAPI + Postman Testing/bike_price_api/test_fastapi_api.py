import json
import subprocess
import sys
import time
import urllib.error
import urllib.request


BASE_URL = "http://127.0.0.1:8000"


def request_json(path, method="GET", body=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    req = urllib.request.Request(
        f"{BASE_URL}{path}", data=data, headers=headers, method=method
    )
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode("utf-8"))


def run_checks():
    status, health = request_json("/health")
    print("GET /health:", status, health)
    assert status == 200 and health["status"] == "ok"

    valid_1 = {
        "age_years": 4,
        "km_driven": 32000,
        "engine_cc": 150,
        "owner_count": 1,
        "brand_tier": 2,
    }
    status, pred_1 = request_json("/predict", method="POST", body=valid_1)
    print("POST /predict (Valid 1):", status, pred_1)
    assert status == 200 and pred_1["predicted_price_inr"] > 0

    valid_2 = {
        "age_years": 2,
        "km_driven": 15000,
        "engine_cc": 125,
        "owner_count": 1,
        "brand_tier": 3,
    }
    status, pred_2 = request_json("/predict", method="POST", body=valid_2)
    print("POST /predict (Valid 2):", status, pred_2)
    assert status == 200 and pred_2["predicted_price_inr"] > 0

    status, err_404 = request_json("/predicts", method="POST", body=valid_1)
    print("POST /predicts (404):", status, err_404)
    assert status == 404

    status, err_405 = request_json("/predict", method="GET")
    print("GET /predict (405):", status, err_405)
    assert status == 405

    missing_engine = {
        "age_years": 4,
        "km_driven": 32000,
        "owner_count": 1,
        "brand_tier": 2,
    }
    status, err_422_missing = request_json("/predict", method="POST", body=missing_engine)
    print("POST /predict missing engine_cc (422):", status, err_422_missing)
    assert status == 422
    assert err_422_missing["error"] == "invalid_input"
    assert "engine_cc" in err_422_missing["fields"]

    invalid_km = {
        "age_years": 4,
        "km_driven": "abc",
        "engine_cc": 150,
        "owner_count": 1,
        "brand_tier": 2,
    }
    status, err_422_type = request_json("/predict", method="POST", body=invalid_km)
    print("POST /predict km_driven='abc' (422):", status, err_422_type)
    assert status == 422
    assert err_422_type["error"] == "invalid_input"
    assert "km_driven" in err_422_type["fields"]

    print("All FastAPI checks passed!")


if __name__ == "__main__":
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "fastapi_app:app", "--port", "8000"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        for _ in range(30):
            try:
                s, _ = request_json("/health")
                if s == 200:
                    break
            except Exception:
                time.sleep(0.3)
        run_checks()
    finally:
        proc.terminate()
        proc.wait(timeout=5)
