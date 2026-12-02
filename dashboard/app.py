import time
import requests
import pandas as pd
import streamlit as st

st.set_page_config(page_title="UPI Fraud Detector", layout="wide")
st.title("Real-Time UPI Fraud Detection")

try:
    data = requests.get("http://127.0.0.1:8000/recent", timeout=2).json()
except Exception:
    data = []
    st.error("API se connect nahi ho paya. uvicorn chal raha hai?")

if data:
    df = pd.DataFrame(data)
    total = len(df)
    fraud = int(df["flagged"].sum())

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Transactions", total)
    c2.metric("Fraud Alerts", fraud)
    c3.metric("Fraud %", f"{fraud / total * 100:.1f}%")

    st.subheader("Fraud score (latest transactions)")
    st.line_chart(df["fraud_score"])

    st.subheader("Live transactions")
    cols = ["time", "txn_id", "sender", "receiver", "amount",
            "city", "device", "fraud_score", "flagged"]
    view = df[cols].iloc[::-1]
    st.dataframe(
        view.style.apply(
            lambda r: ["background-color: #ffcccc" if r["flagged"] else ""] * len(r),
            axis=1,
        ),
        use_container_width=True,
    )
else:
    st.info("Abhi koi transaction nahi aaya. Simulator chalao.")

time.sleep(2)
st.rerun()