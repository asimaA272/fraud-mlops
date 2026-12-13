import os
import random

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from prometheus_client import Counter
from prometheus_fastapi_instrumentator import Instrumentator
from pydantic import BaseModel

MODEL_PATH = os.getenv("MODEL_PATH", "model/model.joblib")
SAMPLES_PATH = os.getenv("SAMPLES_PATH", "model/samples.csv")

model = joblib.load(MODEL_PATH)
model.n_jobs = 1
FEATURES = list(model.feature_names_in_)
samples = pd.read_csv(SAMPLES_PATH) if os.path.exists(SAMPLES_PATH) else None

PREDICTIONS = Counter("fraud_predictions_total",
                      "Total predictions by result", ["result"])

app = FastAPI(title="Real-Time Fraud Detection API")
Instrumentator().instrument(app).expose(app)  # /metrics


class Txn(BaseModel):
    features: dict[str, float]


class Batch(BaseModel):
    rows: list[dict[str, float]]


def _score(df: pd.DataFrame):
    X = df.reindex(columns=FEATURES, fill_value=0.0)
    probs = model.predict_proba(X)[:, 1]
    out = []
    for p in probs:
        label = "Fraudulent" if p >= 0.5 else "Legitimate"
        PREDICTIONS.labels(result=label).inc()
        out.append({"fraud_probability": round(float(p), 4),
                    "prediction": label})
    return out


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(t: Txn):
    return _score(pd.DataFrame([t.features]))[0]


@app.post("/predict_batch")
def predict_batch(b: Batch):
    if not b.rows:
        raise HTTPException(400, "rows empty")
    return _score(pd.DataFrame(b.rows))


@app.get("/sample/{kind}")
def sample(kind: str):
    """kind = fraud | legit : GUI ke liye misaal transaction."""
    if samples is None:
        raise HTTPException(404, "samples not available")
    want = 1 if kind == "fraud" else 0
    row = samples[samples["Class"] == want].drop(columns=["Class"])
    row = row.iloc[random.randrange(len(row))]
    return {"features": {k: float(v) for k, v in row.items()}}
