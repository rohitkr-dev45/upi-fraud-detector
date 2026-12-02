import os
import sys
import pickle

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel
from simulator.generate import PROFILE

app = FastAPI()

with open("model/model.pkl", "rb") as f:
    model = pickle.load(f)

FEATURES = ["amount_ratio", "device_changed", "city_changed"]
recent = []


class Txn(BaseModel):
    txn_id: str
    sender: str
    receiver: str
    amount: float
    device: str
    city: str
    user_avg: float
    time: str


@app.post("/score")
def score(t: Txn):
    p = PROFILE.get(t.sender, {"device": t.device, "city": t.city})
    row = pd.DataFrame([{
        "amount_ratio": t.amount / t.user_avg,
        "device_changed": int(t.device != p["device"]),
        "city_changed": int(t.city != p["city"]),
    }])[FEATURES]

    fraud_score = float(model.predict_proba(row)[0][1])
    rule_hit = t.amount >= 25000
    result = {
        **t.dict(),
        "fraud_score": round(fraud_score, 3),
        "rule_hit": rule_hit,
        "flagged": fraud_score > 0.5 or rule_hit,
    }
    recent.append(result)
    del recent[:-200]
    return result


@app.get("/recent")
def get_recent():
    return recent[-50:]