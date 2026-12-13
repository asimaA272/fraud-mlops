"""Random Forest train karo, MLflow mein log karo, model/ mein save karo."""
import os
import joblib
import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (f1_score, precision_score, recall_score,
                             roc_auc_score)
from sklearn.model_selection import train_test_split

DATA_PATH = os.getenv("DATA_PATH", "data/creditcard.csv")
TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db")

mlflow.set_tracking_uri(TRACKING_URI)
mlflow.set_experiment("fraud-detection")

df = pd.read_csv(DATA_PATH)
X, y = df.drop("Class", axis=1), df["Class"]
Xtr, Xte, ytr, yte = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)

params = dict(n_estimators=100, max_depth=12, class_weight="balanced",
              n_jobs=-1, random_state=42)

with mlflow.start_run():
    model = RandomForestClassifier(**params).fit(Xtr, ytr)
    pred = model.predict(Xte)
    proba = model.predict_proba(Xte)[:, 1]
    metrics = {
        "precision": precision_score(yte, pred, zero_division=0),
        "recall": recall_score(yte, pred, zero_division=0),
        "f1": f1_score(yte, pred, zero_division=0),
        "roc_auc": roc_auc_score(yte, proba),
    }
    mlflow.log_params(params)
    mlflow.log_metrics(metrics)
    mlflow.sklearn.log_model(model, artifact_path="model",
                             registered_model_name="fraud-rf")
    print("Metrics:", {k: round(v, 4) for k, v in metrics.items()})

os.makedirs("model", exist_ok=True)
joblib.dump(model, "model/model.joblib", compress=3)

# GUI/API demo ke liye test set se kuch misaal transactions
fraud = Xte[yte == 1].head(5)
legit = Xte[yte == 0].head(5)
pd.concat([fraud.assign(Class=1), legit.assign(Class=0)]).to_csv(
    "model/samples.csv", index=False)
print("Model saved -> model/model.joblib")
