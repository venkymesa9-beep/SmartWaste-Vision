from pathlib import Path
from collections import Counter
import math
import cv2

ROOT = Path("dataset/audit_source")

CLASS_NAMES = [
    "CigaretteButt",
    "GlassBottle",
    "MetalCans",
    "OrganicWaste",
    "PaperCARDBOAD",
    "PaperCup",
    "PlasticBag",
    "PlasticBottle",
    "PlasticCup",
    "waste",
]

SPLITS = ["train", "valid", "test"]
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

def polygon_area(points):
    x = points[:, 0]
    y = points[:, 1]
    return abs(
        sum(
            x[i] * y[(i + 1) % len(points)]
            - x[(i + 1) % len(points)] * y[i]
            for i in range(len(points))
        )
    ) / 2

class_counts = Counter()
errors = []
empty_labels = []
missing_images = []
unreadable_images = []
total_objects = 0

print("SMARTWASTE VISION - STRICT DATASET AUDIT")

for split in SPLITS:
    split_root = ROOT / split
    image_dir = split_root / "images"
    label_dir = split_root / "labels"

    if not image_dir.is_dir() or not label_dir.is_dir():
        errors.append(f"{split}: images or labels directory missing")
        continue

    image_files = {
        p.stem: p
        for p in image_dir.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
    }

    label_files = sorted(label_dir.glob("*.txt"))
    split_objects = 0

    print(f"\n--- {split.upper()} ---")
    print("Images:", len(image_files))
    print("Label files:", len(label_files))

    for label_path in label_files:
        image_path = image_files.get(label_path.stem)

        if image_path is None:
            missing_images.append(str(label_path))
            continue

        image = cv2.imread(str(image_path))
        if image is None:
            unreadable_images.append(str(image_path))
            continue

        content = label_path.read_text(encoding="utf-8").strip()

        if not content:
            empty_labels.append(str(label_path))
            continue

        for line_number, line in enumerate(content.splitlines(), 1):
            parts = line.split()
            location = f"{label_path}, line {line_number}"

            try:
                if len(parts) < 7 or (len(parts) - 1) % 2 != 0:
                    raise ValueError("Polygon needs at least 3 coordinate pairs")

                class_id = int(parts[0])
                if not 0 <= class_id < len(CLASS_NAMES):
                    raise ValueError("Class ID outside 0-9")

                coords = [float(value) for value in parts[1:]]

                if not all(math.isfinite(value) for value in coords):
                    raise ValueError("Non-finite coordinate")

                if any(value < 0 or value > 1 for value in coords):
                    raise ValueError("Coordinate outside [0, 1]")

                points = [
                    (coords[i], coords[i + 1])
                    for i in range(0, len(coords), 2)
                ]

                if len(set(points)) < 3:
                    raise ValueError("Fewer than 3 distinct vertices")

                area = polygon_area(
                    __import__("numpy").array(points, dtype=float)
                )

                if area <= 1e-10:
                    raise ValueError("Polygon has zero or negligible area")

                class_counts[class_id] += 1
                split_objects += 1
                total_objects += 1

            except (ValueError, OverflowError) as exc:
                errors.append(f"{location}: {exc}")

    print("Valid polygons:", split_objects)

print("\n===== CLASS DISTRIBUTION =====")
for class_id, name in enumerate(CLASS_NAMES):
    print(f"{class_id}: {name}: {class_counts[class_id]}")

print("\n===== VALIDATION SUMMARY =====")
print("Total valid polygons:", total_objects)
print("Empty label files:", len(empty_labels))
print("Missing images:", len(missing_images))
print("Unreadable images:", len(unreadable_images))
print("Invalid annotation lines:", len(errors))

for title, items in [
    ("MISSING IMAGES", missing_images),
    ("UNREADABLE IMAGES", unreadable_images),
    ("INVALID ANNOTATIONS", errors),
]:
    if items:
        print(f"\n{title} (first 20):")
        for item in items[:20]:
            print(item)

if errors or missing_images or unreadable_images:
    print("\nAUDIT RESULT: FAILED - review the reported problems.")
else:
    print("\nAUDIT RESULT: PASSED BASIC GEOMETRY AND FILE CHECKS.")
