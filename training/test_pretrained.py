from pathlib import Path
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "pretrained" / "yolo26n-seg.pt"
IMAGE_DIR = ROOT / "dataset" / "prepared" / "images" / "test"
OUTPUT_DIR = ROOT / "results" / "sample_predictions" / "pretrained_baseline"

if not MODEL_PATH.is_file():
    raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

images = sorted(
    p for p in IMAGE_DIR.iterdir()
    if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
)

if not images:
    raise RuntimeError(f"No test images found in {IMAGE_DIR}")

# Use only five images for a quick inference check.
sample_images = images[:5]

print(f"Model: {MODEL_PATH}")
print(f"Testing {len(sample_images)} images")

model = YOLO(str(MODEL_PATH))

results = model.predict(
    source=[str(p) for p in sample_images],
    imgsz=640,
    conf=0.25,
    save=True,
    project=str(OUTPUT_DIR.parent),
    name=OUTPUT_DIR.name,
    exist_ok=True,
    device="cpu",
    verbose=False,
)

for image_path, result in zip(sample_images, results):
    count = len(result.boxes) if result.boxes is not None else 0
    print(f"{image_path.name}: {count} detections")

print(f"Baseline inference completed.")
print(f"Predictions saved under: {OUTPUT_DIR}")
