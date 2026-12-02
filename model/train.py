import os
import sys
import pickle
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from simulator.generate import make_transaction, PROFILE

FEATURES = ["amount_ratio", "device_changed", "city_changed"]


def to_features(t):
    p = PROFILE[t["sender"]]
    return {
        "amount_ratio": t["amount"] / t["user_avg"],
        "device_changed": int(t["device"] != p["device"]),
        "city_changed": int(t["city"] != p["city"]),
    }


rows = []
for _ in range(20000):
    t = make_transaction(fraud=random.random() < 0.03)
    row = to_features(t)
    row["is_fraud"] = t["is_fraud"]
    rows.append(row)

df = pd.DataFrame(rows)
df.to_csv("data/transactions.csv", index=False)

X = df[FEATURES]
y = df["is_fraud"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

model = XGBClassifier(
    n_estimators=100,
    max_depth=4,
    scale_pos_weight=(y_train == 0).sum() / (y_train == 1).sum(),
)
model.fit(X_train, y_train)

print(classification_report(y_test, model.predict(X_test)))

with open("model/model.pkl", "wb") as f:
    pickle.dump(model, f)
print("Model saved: model/model.pkl")