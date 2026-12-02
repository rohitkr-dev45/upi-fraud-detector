import io
import re
from datetime import datetime

import easyocr
import numpy as np
import streamlit as st
from PIL import Image

st.set_page_config(page_title="Payment Screenshot Checker")
st.title("Payment Screenshot Checker")
st.caption("Suspicion check only. Final proof is the bank credit SMS / statement.")


@st.cache_resource
def get_reader():
    return easyocr.Reader(["en"], verbose=False)


WORDS = {
    "ten": 10, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
    "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
}


def check(img):
    lines = get_reader().readtext(np.array(img.convert("RGB")), detail=0)
    text = "\n".join(lines)
    flags = []

    m = re.search(r"Ref\s*No[:.\s]*([0-9][0-9A-Za-z]*)", text, re.I)
    utr = m.group(1) if m else None
    if not utr:
        flags.append(("UPI Ref No nahi mila", 30))
    elif not utr.isdigit():
        flags.append((f"UTR me non-digit character hai: {utr}", 40))
    elif len(utr) != 12:
        flags.append((f"UTR {len(utr)} digit ka hai (12 hona chahiye)", 40))

    amount = None
    for i, line in enumerate(lines):
        if line.strip().lower() == "amount" and i + 1 < len(lines):
            digits = re.sub(r"[^\d]", "", lines[i + 1])
            if digits:
                amount = int(digits)
                words_line = lines[i + 2].lower() if i + 2 < len(lines) else ""
                for w, v in WORDS.items():
                    if w in words_line and str(amount).endswith(str(v)) and amount != v:
                        amount = v
            break
    if amount is None:
        flags.append(("Amount nahi mila", 20))

    dt = None
    m = re.search(r"(\d{1,2}:\d{2}\s*[AP]M),?\s*(\d{1,2}\s+[A-Za-z]{3}\s+\d{4})", text)
    if m:
        try:
            dt = datetime.strptime(f"{m.group(2)} {m.group(1)}", "%d %b %Y %I:%M %p")
        except ValueError:
            pass
    if dt is None:
        flags.append(("Date/time nahi mila ya format galat", 20))
    elif dt > datetime.now():
        flags.append(("Date-time future ka hai", 50))

    low = text.lower()
    if re.search(r"pending|processing|failed|declined", low):
        flags.append(("Status Success nahi hai (pending/failed)", 40))
    elif "success" not in low:
        flags.append(("'Success' status nahi mila", 30))

    try:
        software = str(img.getexif().get(305, "")).lower()
        if any(w in software for w in ("photoshop", "gimp", "canva", "picsart", "snapseed")):
            flags.append((f"Edit software mila: {software}", 60))
    except Exception:
        pass

    score = min(100, sum(p for _, p in flags))
    return amount, utr, dt, score, flags


up = st.file_uploader("Screenshot upload karo", type=["jpg", "jpeg", "png"])
if up:
    img = Image.open(io.BytesIO(up.read()))
    st.image(img, width=300)
    with st.spinner("Checking..."):
        amount, utr, dt, score, flags = check(img)

    c1, c2, c3 = st.columns(3)
    c1.metric("Amount", amount)
    c2.metric("UTR", utr)
    c3.metric("Date-time", str(dt))

    st.metric("Suspicion score", f"{score} / 100")
    if score >= 40:
        st.error("Suspicious")
    elif score > 0:
        st.warning("Thoda shak")
    else:
        st.success("Koi red flag nahi mila")
    for reason, _ in flags:
        st.write("-", reason)