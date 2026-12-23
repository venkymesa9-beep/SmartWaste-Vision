from pathlib import Path
import csv
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "dataset/dataset_audit/manual_class_review.csv"
OUTPUT = ROOT / "dataset/dataset_audit/plastic_cup_review_sheet_large.jpg"

records = []

with CSV_PATH.open("r", encoding="utf-8", newline="") as f:
    for row in csv.DictReader(f):
        if row["source_class"] == "PlasticCup":
            records.append(row)

if not records:
    raise RuntimeError("No waste annotations found in the review CSV.")

CELL_W, CELL_H = 900, 700
IMAGE_W, IMAGE_H = 860, 620
COLUMNS = 2
ROWS = (len(records) + COLUMNS - 1) // COLUMNS

sheet = np.full(
    (ROWS * CELL_H, COLUMNS * CELL_W, 3),
    245,
    dtype=np.uint8
)

for index, row in enumerate(records):
    image_path = ROOT / row["image_path"]
    image = cv2.imread(str(image_path))

    if image is None:
        print("WARNING: Could not read:", image_path)
        continue

    values = [float(x) for x in row["polygon_coordinates"].split()]
    if len(values) < 6 or len(values) % 2 != 0:
        print("WARNING: Invalid polygon:", row["label_path"])
        continue

    points = np.array([
        [round(values[i] * image.shape[1]),
         round(values[i + 1] * image.shape[0])]
        for i in range(0, len(values), 2)
    ], dtype=np.int32)

    cv2.polylines(image, [points], True, (0, 0, 255), 3)

    scale = min(IMAGE_W / image.shape[1], IMAGE_H / image.shape[0])
    new_w = max(1, round(image.shape[1] * scale))
    new_h = max(1, round(image.shape[0] * scale))
    image = cv2.resize(image, (new_w, new_h))

    x = (index % COLUMNS) * CELL_W
    y = (index // COLUMNS) * CELL_H

    sheet[y:y + new_h, x:x + new_w] = image

    label = (
        f"{index + 1}. {row['split']} | "
        f"{Path(row['image_path']).name[:35]}"
    )
    cv2.putText(
        sheet, label, (x + 5, y + IMAGE_H + 25),
        cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1
    )

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
if not cv2.imwrite(str(OUTPUT), sheet):
    raise RuntimeError("Could not save review sheet.")

print("Saved:", OUTPUT)
print("PlasticCup annotations:", len(records))
print("Sheet dimensions:", sheet.shape[1], "x", sheet.shape[0])
