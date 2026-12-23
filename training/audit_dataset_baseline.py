import zipfile
from collections import Counter

ZIP_PATH = "dataset/raw/WasteDataset.v2-wastedataset2.yolo26.zip"

class_names = [
    "CigaretteButt", "GlassBottle", "MetalCans", "OrganicWaste",
    "PaperCARDBOAD", "PaperCup", "PlasticBag", "PlasticBottle",
    "PlasticCup", "waste"
]

with zipfile.ZipFile(ZIP_PATH) as z:
    files = set(z.namelist())
    class_counts = Counter()
    split_stats = Counter()
    invalid = []
    total_objects = 0

    for name in sorted(files):
        if not name.endswith(".txt") or "/labels/" not in name:
            continue

        split = name.split("/")[0]
        content = z.read(name).decode("utf-8").strip()

        if not content:
            split_stats[(split, "empty_labels")] += 1
            continue

        image_name = name.replace("/labels/", "/images/").rsplit(".", 1)[0] + ".jpg"
        if image_name not in files:
            split_stats[(split, "missing_images")] += 1

        for line_number, line in enumerate(content.splitlines(), 1):
            parts = line.split()
            try:
                if len(parts) < 7 or (len(parts) - 1) % 2 != 0:
                    raise ValueError("Invalid polygon coordinate count")

                class_id = int(parts[0])
                coords = [float(x) for x in parts[1:]]

                if not 0 <= class_id < len(class_names):
                    raise ValueError("Class ID outside 0-9")

                if any(not 0 <= x <= 1 for x in coords):
                    raise ValueError("Coordinate outside 0-1")

                class_counts[class_id] += 1
                total_objects += 1
                split_stats[(split, "valid_polygons")] += 1

            except Exception as e:
                invalid.append(f"{name}, line {line_number}: {e}")

    print("===== CLASS DISTRIBUTION =====")
    for i, class_name in enumerate(class_names):
        print(f"{i}: {class_name}: {class_counts[i]} objects")

    print("\n===== SPLIT SUMMARY =====")
    for split in ["train", "valid", "test"]:
        image_count = sum(
            1 for f in files
            if f.startswith(split + "/images/") and f.lower().endswith(".jpg")
        )
        label_count = sum(
            1 for f in files
            if f.startswith(split + "/labels/") and f.endswith(".txt")
        )
        print(f"{split}: {image_count} images, {label_count} label files")
        print("  Valid polygons:", split_stats[(split, "valid_polygons")])
        print("  Empty labels:", split_stats[(split, "empty_labels")])
        print("  Missing images:", split_stats[(split, "missing_images")])

    print("\nTotal annotated objects:", total_objects)
    print("Invalid annotation lines:", len(invalid))
    for item in invalid[:20]:
        print("INVALID:", item)
