from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "dataset" / "audit_source"
OUTPUT = ROOT / "dataset" / "dataset_audit" / "manual_class_review.csv"

SOURCE_CLASSES = {
    4: "PaperCARDBOAD",
    5: "PaperCup",
    8: "PlasticCup",
    9: "waste",
}

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
rows = []

for split in ("train", "valid", "test"):
    labels_dir = DATASET / split / "labels"
    images_dir = DATASET / split / "images"

    if not labels_dir.is_dir() or not images_dir.is_dir():
        raise FileNotFoundError(f"Missing images or labels directory for {split}")

    image_lookup = {
        p.stem: p for p in images_dir.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
    }

    for label_file in sorted(labels_dir.glob("*.txt")):
        image_file = image_lookup.get(label_file.stem)

        if image_file is None:
            print(f"WARNING: No matching image for {label_file}")
            continue

        for line_number, line in enumerate(
            label_file.read_text(encoding="utf-8").splitlines(), start=1
        ):
            parts = line.split()
            if not parts:
                continue

            try:
                class_id = int(parts[0])
            except ValueError:
                continue

            if class_id not in SOURCE_CLASSES:
                continue

            rows.append({
                "split": split,
                "image_path": str(image_file.relative_to(ROOT)),
                "label_path": str(label_file.relative_to(ROOT)),
                "line_number": line_number,
                "source_class_id": class_id,
                "source_class": SOURCE_CLASSES[class_id],
                "target_class": "",
                "review_status": "PENDING",
                "polygon_coordinates": " ".join(parts[1:]),
            })

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=[
        "split", "image_path", "label_path", "line_number",
        "source_class_id", "source_class", "target_class",
        "review_status", "polygon_coordinates"
    ])
    writer.writeheader()
    writer.writerows(rows)

print(f"Review manifest created: {OUTPUT}")
print(f"Ambiguous annotations requiring review: {len(rows)}")

for name in SOURCE_CLASSES.values():
    count = sum(row["source_class"] == name for row in rows)
    print(f"{name}: {count}")
