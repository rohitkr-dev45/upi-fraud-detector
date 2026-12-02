import os
import sys
import time
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import requests
from simulator.generate import make_transaction

URL = "http://127.0.0.1:8000/score"

while True:
    fraud = random.random() < 0.1
    txn = make_transaction(fraud=fraud)
    txn.pop("is_fraud")
    r = requests.post(URL, json=txn).json()
    tag = "FRAUD ALERT" if r["flagged"] else "ok"
    print(f"{r['txn_id']} | Rs {r['amount']:>6} | score {r['fraud_score']:.2f} | {tag}")
    time.sleep(1)