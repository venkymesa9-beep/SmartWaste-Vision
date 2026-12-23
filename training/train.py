from pathlib import Path
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[1]

MODEL_PATH = ROOT / "models" / "pretrained" / "yolo26n-seg.pt"
DATA_YAML = ROOT / "dataset" / "prepared" / "data.yaml"
OUTPUT_DIR = ROOT / "results" / "training"

if not MODEL_PATH.is_file():
    raise FileNotFoundError(f"Pretrained model not found: {MODEL_PATH}")

if not DATA_YAML.is_file():
    raise FileNotFoundError(f"Dataset configuration not found: {DATA_YAML}")

print("Starting YOLO26n-Seg fine-tuning")
print(f"Model: {MODEL_PATH}")
print(f"Dataset: {DATA_YAML}")
print("Device: CPU")

model = YOLO(str(MODEL_PATH))

results = model.train(
    data=str(DATA_YAML),
    epochs=5,
    imgsz=640,
    batch=1,
    workers=0,
    device="cpu",
    project=str(OUTPUT_DIR),
    name="yolo26n_seg_smoke_test",
    exist_ok=True,
    plots=True,
    save=True,
    patience=5,
    cache=False,
)

print("Training run completed.")
print(f"Results directory: {OUTPUT_DIR / 'yolo26n_seg_smoke_test'}")
