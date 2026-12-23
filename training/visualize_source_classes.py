from pathlib import Path
import cv2
import numpy as np

ROOT = Path("dataset/audit_source/train")
OUTPUT = Path("dataset/dataset_audit/source_class_samples.jpg")

names = [
    "CigaretteButt", "GlassBottle", "MetalCans", "OrganicWaste",
    "PaperCARDBOAD", "PaperCup", "PlasticBag", "PlasticBottle",
    "PlasticCup", "waste"
]

samples = {i: [] for i in range(len(names))}

for label_path in sorted((ROOT / "labels").glob("*.txt")):
    lines = label_path.read_text(encoding="utf-8").splitlines()
    present = set()

    for line in lines:
        parts = line.split()
        if len(parts) < 7:
            continue
        try:
            class_id = int(parts[0])
            coords = np.array([float(x) for x in parts[1:]])
            if 0 <= class_id < len(names) and len(coords) >= 6:
                present.add(class_id)
        except ValueError:
            continue

    for class_id in present:
        if len(samples[class_id]) < 2:
            samples[class_id].append(label_path)

    if all(len(v) == 2 for v in samples.values()):
        break

tiles = []
tile_w, tile_h = 480, 340

for class_id, class_name in enumerate(names):
    for label_path in samples[class_id]:
        stem = label_path.stem
        image_path = ROOT / "images" / f"{stem}.jpg"

        if not image_path.exists():
            continue

        image = cv2.imread(str(image_path))
        if image is None:
            continue

        h, w = image.shape[:2]

        for line in label_path.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if len(parts) < 7:
                continue

            try:
                cid = int(parts[0])
                coords = np.array([float(x) for x in parts[1:]])
                if cid != class_id or len(coords) % 2:
                    continue

                points = coords.reshape(-1, 2)
                points[:, 0] *= w
                points[:, 1] *= h
                polygon = points.astype(np.int32)

                cv2.polylines(image, [polygon], True, (0, 255, 0), 3)
                overlay = image.copy()
                cv2.fillPoly(overlay, [polygon], (0, 255, 0))
                image = cv2.addWeighted(overlay, 0.20, image, 0.80, 0)
            except (ValueError, cv2.error):
                continue

        image = cv2.resize(image, (tile_w, tile_h - 35))
        tile = np.full((tile_h, tile_w, 3), 255, dtype=np.uint8)
        tile[35:, :] = image
        cv2.putText(
            tile, class_name, (10, 25),
            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2
        )
        tiles.append((class_id, tile))

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

rows = []
for class_id in range(len(names)):
    class_tiles = [tile for cid, tile in tiles if cid == class_id]
    while len(class_tiles) < 2:
        class_tiles.append(np.full((tile_h, tile_w, 3), 255, dtype=np.uint8))
    rows.append(np.hstack(class_tiles[:2]))

sheet = np.vstack(rows)
cv2.imwrite(str(OUTPUT), sheet)

print("Saved:", OUTPUT)
print("Examples found per class:")
for i, name in enumerate(names):
    print(f"{i}: {name} — {len(samples[i])}")
