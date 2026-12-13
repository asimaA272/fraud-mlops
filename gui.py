import os

import pandas as pd
import requests
import streamlit as st

API = os.getenv("API_URL", "http://localhost:8000")
FEATURES = ["Time"] + [f"V{i}" for i in range(1, 29)] + ["Amount"]

st.set_page_config(page_title="Fraud Detection", page_icon="🛡️", layout="wide")
st.title("🛡️ Real-Time Fraud Detection")
st.caption(f"API: {API}")

for f in FEATURES:
    st.session_state.setdefault(f, 0.0)


def load_sample(kind):
    try:
        r = requests.get(f"{API}/sample/{kind}", timeout=10)
        r.raise_for_status()
        for k, v in r.json()["features"].items():
            st.session_state[k] = float(v)
    except Exception as e:
        st.session_state["_err"] = str(e)


tab1, tab2 = st.tabs(["Single Transaction", "Batch CSV"])

with tab1:
    b1, b2, _ = st.columns([1, 1, 4])
    b1.button("Load fraud example", on_click=load_sample, args=("fraud",))
    b2.button("Load legit example", on_click=load_sample, args=("legit",))
    if "_err" in st.session_state:
        st.warning(st.session_state.pop("_err"))

    c1, c2 = st.columns(2)
    c1.number_input("Time", key="Time", format="%.4f")
    c2.number_input("Amount", key="Amount", min_value=0.0, format="%.4f")
    with st.expander("PCA features V1-V28"):
        cols = st.columns(4)
        for i in range(1, 29):
            cols[(i - 1) % 4].number_input(f"V{i}", key=f"V{i}", format="%.4f")

    if st.button("Predict", type="primary"):
        feats = {f: float(st.session_state[f]) for f in FEATURES}
        try:
            r = requests.post(f"{API}/predict", json={"features": feats},
                              timeout=10).json()
            msg = f"{r['prediction']} - probability {r['fraud_probability']:.2%}"
            (st.error if r["prediction"] == "Fraudulent" else st.success)(msg)
        except Exception as e:
            st.error(f"API error: {e}")

with tab2:
    f = st.file_uploader("Upload CSV (Time, V1..V28, Amount)", type="csv")
    if f:
        df = pd.read_csv(f).drop(columns=["Class"], errors="ignore").head(500)
        rows = df.to_dict(orient="records")
        out = requests.post(f"{API}/predict_batch", json={"rows": rows},
                            timeout=60).json()
        res = pd.concat([df.reset_index(drop=True), pd.DataFrame(out)], axis=1)
        st.metric("Fraud found", int((res["prediction"] == "Fraudulent").sum()))
        st.dataframe(res)
