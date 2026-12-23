from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "dataset" / "audit_source"
DEST = ROOT / "dataset" / "prepared"

SPLITS = {
    "train": "train",
    "val": "valid",
    "test": "test",
}

for target_split, source_split in SPLITS.items():
    for folder in ("images", "labels"):
        src = SOURCE / source_split / folder
        dst = DEST / folder / target_split

        if not src.is_dir():
            raise FileNotFoundError(f"Missing source folder: {src}")

        if dst.exists() and any(dst.iterdir()):
            raise FileExistsError(
                f"Destination is not empty: {dst}. "
                "Stopping to protect existing files."
            )

        dst.mkdir(parents=True, exist_ok=True)
        shutil.copytree(src, dst, dirs_exist_ok=True)

        print(f"Copied {source_split}/{folder} -> {dst.relative_to(ROOT)}")

print("\nDataset preparation copy completed.")
