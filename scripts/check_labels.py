# check_labels.py
# checks that every row in labels.csv points to a real image file,
# then prints how many examples each split and class has.
# run from the project root: python3 scripts/check_labels.py

import csv
import os
import sys
from collections import Counter

ROOT = "data/training"
CSV_PATH = os.path.join(ROOT, "labels", "labels.csv")

# source_film names that differ from their image folder names
FOLDERS = {
    "when_marnie_was_there": "marnie",
    "synthetic_blender": "synthetic",
}

with open(CSV_PATH, newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

missing = []
counts = Counter()
for r in rows:
    folder = FOLDERS.get(r["source_film"], r["source_film"])
    path = os.path.join(ROOT, "images", folder, r["filename"])
    if not os.path.exists(path):
        missing.append(path)
    counts[r["split"]] += 1

print(f"rows: {len(rows)}")
for split in ("train", "val", "test"):
    sub = [r for r in rows if r["split"] == split]
    two_d = sum(int(r["2d"]) for r in sub)
    three_d = sum(int(r["3d"]) for r in sub)
    cel = sum(int(r["cel_shading"]) for r in sub)
    print(f"{split:5} total={len(sub):4}  2d={two_d:4}  3d={three_d:4}  cel_shading={cel:4}")

if missing:
    print(f"\nmissing image files: {len(missing)}")
    for p in missing[:10]:
        print("  ", p)
    if len(missing) > 10:
        print("   ...")
    sys.exit(1)
print("\nall image files found")