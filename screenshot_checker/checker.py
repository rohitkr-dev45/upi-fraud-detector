import os
import re
import sys
from datetime import datetime

import easyocr
from PIL import Image

folder = os.path.dirname(os.path.abspath(__file__))
name = sys.argv[1] if len(sys.argv) > 1 else "test1.jpeg"
path = os.path.join(folder, name)
if not os.path.exists(path):
    raise SystemExit(f"{name} folder me nahi mila")
print("Reading file:", path)

reader = easyocr.Reader(["en"], verbose=False)
lines = reader.readtext(path, detail=0)
text = "\n".join(lines)

print("---- RAW OCR ----")
print(text)
print("-----------------")

flags = []   # (reason, points)

WORDS = {
    "ten": 10, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
    "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
}

# 1. UTR / UPI Ref No
m = re.search(r"Ref\s*No[:.\s]*([0-9][0-9A-Za-z]*)", text, re.I)
utr = m.group(1) if m else None
if not utr:
    flags.append(("UPI Ref No nahi mila", 30))
elif not utr.isdigit():
    flags.append((f"UTR me non-digit character hai: {utr}", 40))
elif len(utr) != 12:
    flags.append((f"UTR {len(utr)} digit ka hai (12 hona chahiye)", 40))

# 2. Amount (number + words match)
amount = None
for i, line in enumerate(lines):
    if line.strip().lower() == "amount" and i + 1 < len(lines):
        digits = re.sub(r"[^\d]", "", lines[i + 1])
        if digits:
            amount = int(digits)
            words_line = lines[i + 2].lower() if i + 2 < len(lines) else ""
            for w, v in WORDS.items():
                if w in words_line:
                    # Rupee symbol aksar extra '8' ban jaata hai
                    if str(amount).endswith(str(v)) and amount != v:
                        amount = v
        break

if amount is None:
    flags.append(("Amount nahi mila", 20))

# 3. Date-time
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

# 4. Status
low = text.lower()
if re.search(r"pending|processing|failed|declined", low):
    flags.append(("Status Success nahi hai (pending/failed)", 40))
elif "success" not in low:
    flags.append(("'Success' status nahi mila", 30))

# 5. Metadata (editing software)
try:
    exif = Image.open(path).getexif()
    software = str(exif.get(305, "")).lower()
    if any(w in software for w in ("photoshop", "gimp", "canva", "picsart", "snapseed")):
        flags.append((f"Edit software mila: {software}", 60))
except Exception:
    pass

score = min(100, sum(p for _, p in flags))

print("---- Nikala hua data ----")
print("Amount:", amount)
print("UTR:", utr)
print("Date-time:", dt)
print()
print("---- Result ----")
print("Suspicion score:", score, "/ 100")
if flags:
    for reason, pts in flags:
        print(" -", reason)
else:
    print("Koi red flag nahi mila")
print()
print("Note: final proof receiver ka bank credit SMS / statement hi hai.")