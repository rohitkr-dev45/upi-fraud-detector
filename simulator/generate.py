import random
import uuid
from datetime import datetime

USERS = [f"user{i}@upi" for i in range(1, 51)]
CITIES = ["Delhi", "Mumbai", "Pune", "Bangalore", "Kolkata"]
DEVICES = [f"device{i}" for i in range(1, 31)]

# Har user ka apna normal device, city aur average amount
random.seed(42)
PROFILE = {
    u: {
        "device": random.choice(DEVICES),
        "city": random.choice(CITIES),
        "avg": random.randint(200, 2000),
    }
    for u in USERS
}


def make_transaction(fraud=False):
    sender = random.choice(USERS)
    receiver = random.choice([u for u in USERS if u != sender])
    p = PROFILE[sender]

    if fraud:
        amount = p["avg"] * random.randint(10, 40)
        device = random.choice([d for d in DEVICES if d != p["device"]])
        city = random.choice([c for c in CITIES if c != p["city"]])
    else:
        amount = max(10, int(random.gauss(p["avg"], p["avg"] * 0.3)))
        device = p["device"]
        city = p["city"]

    return {
        "txn_id": str(uuid.uuid4())[:8],
        "sender": sender,
        "receiver": receiver,
        "amount": amount,
        "device": device,
        "city": city,
        "user_avg": p["avg"],
        "time": datetime.now().isoformat(timespec="seconds"),
        "is_fraud": 1 if fraud else 0,
    }


if __name__ == "__main__":
    for _ in range(5):
        print(make_transaction(fraud=random.random() < 0.2))