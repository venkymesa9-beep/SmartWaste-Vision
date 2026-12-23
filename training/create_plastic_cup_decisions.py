from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parents[1]

SOURCE = ROOT / "dataset/dataset_audit/manual_class_review.csv"
OUTPUT = ROOT / "dataset/dataset_audit/plastic_cup_review_decisions.csv"

with SOURCE.open("r", encoding="utf-8", newline="") as f:
    records = [
        row for row in csv.DictReader(f)
        if row["source_class"] == "PlasticCup"
    ]

if len(records) != 47:
    raise ValueError(
        f"Expected 47 PlasticCup records, found {len(records)}"
    )

fields = [
    "review_id",
    "split",
    "image_path",
    "label_path",
    "line_number",
    "source_class",
    "target_class",
    "review_status",
    "review_notes",
]

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()

    for index, row in enumerate(records, start=1):
        writer.writerow({
            "review_id": index,
            "split": row["split"],
            "image_path": row["image_path"],
            "label_path": row["label_path"],
            "line_number": row["line_number"],
            "source_class": row["source_class"],
            "target_class": "",
            "review_status": "PENDING",
            "review_notes": "",
        })

print("PlasticCup decision register created.")
print("Total records:", len(records))
print("Initial status: PENDING")
print("Output:", OUTPUT)
