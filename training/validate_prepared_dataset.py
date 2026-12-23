from pathlib import Path
import math

ROOT = Path(__file__).resolve().parents[1] / "dataset" / "prepared"
EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

errors = []
total_images = 0
total_labels = 0
total_polygons = 0

for split in ("train", "val", "test"):
    images = {
        p.stem: p for p in (ROOT / "images" / split).iterdir()
        if p.is_file() and p.suffix.lower() in EXTS
    }
    labels = {
        p.stem: p for p in (ROOT / "labels" / split).glob("*.txt")
    }

    missing_labels = images.keys() - labels.keys()
    missing_images = labels.keys() - images.keys()

    errors.extend(f"{split}: missing label {x}" for x in missing_labels)
    errors.extend(f"{split}: missing image {x}" for x in missing_images)

    total_images += len(images)
    total_labels += len(labels)

    for label_file in labels.values():
        for line_no, line in enumerate(
            label_file.read_text(encoding="utf-8").splitlines(), 1
        ):
            parts = line.split()
            if not parts:
                continue

            try:
                class_id = int(parts[0])
                coords = [float(x) for x in parts[1:]]
            except ValueError:
                errors.append(f"{label_file}:{line_no}: invalid number")
                continue

            if not 0 <= class_id < 10:
                errors.append(f"{label_file}:{line_no}: invalid class ID")
            if len(coords) < 6 or len(coords) % 2:
                errors.append(f"{label_file}:{line_no}: invalid polygon length")
            elif not all(math.isfinite(x) and 0 <= x <= 1 for x in coords):
                errors.append(f"{label_file}:{line_no}: invalid coordinates")
            else:
                total_polygons += 1

    print(f"{split}: images={len(images)}, labels={len(labels)}")

print("Total images:", total_images)
print("Total labels:", total_labels)
print("Valid polygon lines:", total_polygons)
print("Errors:", len(errors))

for error in errors[:30]:
    print("ERROR:", error)

if errors:
    raise SystemExit("VALIDATION FAILED")

print("VALIDATION PASSED")
