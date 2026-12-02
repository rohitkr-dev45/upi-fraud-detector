import os
import easyocr

folder = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(folder, "test1.jpeg")

reader = easyocr.Reader(["en"])
lines = reader.readtext(path, detail=0)

print("---- Screenshot me ye text mila ----")
for line in lines:
    print(line)