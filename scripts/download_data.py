"""Credit Card Fraud dataset (284,807 transactions) OpenML se download karta hai."""
import os
from sklearn.datasets import fetch_openml

OUT = os.getenv("DATA_PATH", "data/creditcard.csv")
if os.path.exists(OUT):
    print(f"{OUT} pehle se maujood hai, download skip.")
else:
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df = fetch_openml(data_id=1597, as_frame=True, parser="auto").frame
    df["Class"] = df["Class"].astype(int)
    df.to_csv(OUT, index=False)
    print("Saved:", OUT, df.shape)
    print(df["Class"].value_counts())
