from fastapi.testclient import TestClient

from app import app

c = TestClient(app)


def test_health():
    assert c.get("/health").json()["status"] == "ok"


def test_predict():
    r = c.post("/predict", json={"features": {"Amount": 10.0}})
    assert r.status_code == 200
    assert r.json()["prediction"] in ("Fraudulent", "Legitimate")


def test_batch():
    r = c.post("/predict_batch", json={"rows": [{"Amount": 1.0}, {"Amount": 2.0}]})
    assert len(r.json()) == 2


def test_metrics():
    assert "fraud_predictions_total" in c.get("/metrics").text
