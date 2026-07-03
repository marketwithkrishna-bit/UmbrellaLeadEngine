import json
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

KEYWORDS = json.loads((ROOT / "config" / "keywords.json").read_text())
CITIES = json.loads((ROOT / "config" / "cities.json").read_text())

QUEUE = []

for city, keyword in product(CITIES, KEYWORDS):
    QUEUE.append(f"{keyword} {city}, West Bengal")

print("=" * 60)
print("UMBRELLA LEAD ENGINE")
print("=" * 60)
print(f"Cities      : {len(CITIES)}")
print(f"Keywords    : {len(KEYWORDS)}")
print(f"Total Queue : {len(QUEUE)}")
print("=" * 60)

for item in QUEUE[:20]:
    print(item)
