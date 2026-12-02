\# Real-Time UPI Fraud Detection + Payment Screenshot Checker
![Dashboard](screenshots/dashboard.png)



Two tools in one project:



1\. \*\*Real-time fraud detection\*\*: simulated UPI transactions are scored by an XGBoost model + rule engine and shown on a live Streamlit dashboard.

2\. \*\*Payment screenshot checker\*\*: OCR (EasyOCR) reads a payment screenshot and flags suspicious signs (UTR length, status, future date, edit software, amount vs words).



\## Tech Stack

Python, FastAPI, XGBoost, Streamlit, EasyOCR, Pandas



\## Run locally

```

pip install -r requirements.txt

pip install easyocr pillow

python model/train.py

uvicorn api.main:app --reload

streamlit run dashboard/app.py

python simulator/run.py

streamlit run screenshot\_checker/app.py

```

Run uvicorn, streamlit and the simulator in separate terminals.



\## Limitations

\- The fraud model is trained on simulated data, so its scores are not real-world accuracy.

\- The screenshot checker detects format and logic inconsistencies only. A careful edit with consistent values can still pass.

\- Final proof of a payment is always the receiver's bank credit SMS / statement.

