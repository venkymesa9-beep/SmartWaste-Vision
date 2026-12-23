from pathlib import Path
import random
import cv2
import numpy as np

ROOT = Path("dataset/audit_source/train")
OUT = Path("dataset/dataset_audit/detailed_class_audit.jpg")

NAMES = {
    0: "CigaretteButt",
    3: "OrganicWaste",
    4: "PaperCARDBOAD",
    5: "PaperCup",
    8: "PlasticCup",
    9: "waste",
}

random.seed(42)
selected = {i: [] for i in NAMES}

for label in (ROOT / "labels").glob("*.txt"):
    lines = label.read_text(encoding="utf-8").splitlines()
    present = set()
    for line in lines:
        p = line.split()
        if len(p) < 7:
            continue
        try:
            cid = int(p[0])
            if cid in NAMES:
                present.add(cid)
        except ValueError:
            pass
    for cid in present:
        selected[cid].append(label)

tiles = []
for cid, name in NAMES.items():
    candidates = selected[cid]
    random.shuffle(candidates)

    for label in candidates[:10]:
        image_path = ROOT / "images" / (label.stem + ".jpg")
        image = cv2.imread(str(image_path))
        if image is None:
            continue

        h, w = image.shape[:2]

        for line in label.read_text(encoding="utf-8").splitlines():
            p = line.split()
            if len(p) < 7:
                continue
            try:
                if int(p[0]) != cid:
                    continue
                xy = np.array([float(v) for v in p[1:]]).reshape(-1, 2)
                xy[:, 0] *= w
                xy[:, 1] *= h
                polygon = xy.astype(np.int32)
                overlay = image.copy()
                cv2.fillPoly(overlay, [polygon], (0, 255, 0))
                image = cv2.addWeighted(overlay, 0.2, image, 0.8, 0)
                cv2.polylines(image, [polygon], True, (0, 255, 0), 2)
            except (ValueError, cv2.error):
                continue

        image = cv2.resize(image, (320, 220))
        tile = np.full((250, 320, 3), 255, dtype=np.uint8)
        tile[30:] = image
        cv2.putText(tile, name, (8, 22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1)
        tiles.append((cid, tile))

rows = []
for cid in NAMES:
    group = [tile for key, tile in tiles if key == cid]
    for start in range(0, len(group), 2):
        pair = group[start:start + 2]
        if len(pair) == 1:
            pair.append(np.full((250, 320, 3), 255, dtype=np.uint8))
        rows.append(np.hstack(pair))

OUT.parent.mkdir(parents=True, exist_ok=True)
cv2.imwrite(str(OUT), np.vstack(rows))

print("Saved:", OUT)
for cid, name in NAMES.items():
    print(name, ":", min(10, len(selected[cid])), "candidate images")
