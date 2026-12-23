import io
import logging
from pathlib import Path

import numpy as np
from PIL import Image, UnidentifiedImageError
from ultralytics import YOLO

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = (
    ROOT / "results" / "training" /
    "yolo26n_seg_smoke_test" / "weights" / "best.pt"
)

MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_IMAGE_PIXELS = 20_000_000
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("smartwaste")

Image.MAX_IMAGE_PIXELS = MAX_IMAGE_PIXELS

app = FastAPI(
    title="SmartWaste Vision API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url=None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

model = None


@app.on_event("startup")
def load_model():
    global model

    if not MODEL_PATH.is_file():
        raise RuntimeError("Trained model file is missing.")

    model = YOLO(str(MODEL_PATH))
    logger.info("SmartWaste model loaded successfully.")


@app.get("/")
def home():
    return {"message": "SmartWaste Vision API is running"}


@app.get("/health")
def health():
    return {
        "status": "healthy" if model is not None else "unavailable",
        "model_loaded": model is not None,
    }


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=415,
            detail="Only JPEG, PNG and WebP images are accepted.",
        )

    content = bytearray()

    try:
        while True:
            chunk = await file.read(1024 * 1024)

            if not chunk:
                break

            content.extend(chunk)

            if len(content) > MAX_FILE_SIZE:
                raise HTTPException(
                    status_code=413,
                    detail="Image exceeds the 5 MB upload limit.",
                )

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded image is empty.",
            )

        try:
            with Image.open(io.BytesIO(content)) as img:
                img.verify()

            with Image.open(io.BytesIO(content)) as img:
                if img.width * img.height > MAX_IMAGE_PIXELS:
                    raise HTTPException(
                        status_code=413,
                        detail="Image dimensions are too large.",
                    )

                image = np.asarray(img.convert("RGB"))

        except HTTPException:
            raise
        except (
            UnidentifiedImageError,
            OSError,
            Image.DecompressionBombError,
        ):
            raise HTTPException(
                status_code=400,
                detail="Invalid or unsafe image file.",
            )

        if model is None:
            raise HTTPException(
                status_code=503,
                detail="Prediction model is unavailable.",
            )

        results = model.predict(
            source=image,
            imgsz=640,
            conf=0.25,
            device="cpu",
            verbose=False,
        )

        result = results[0]
        detections = []

        if result.boxes is not None:
            boxes = result.boxes
            polygons = (
                result.masks.xy
                if result.masks is not None
                else []
            )

            for index in range(len(boxes)):
                class_id = int(boxes.cls[index].item())
                confidence = float(boxes.conf[index].item())
                coordinates = boxes.xyxy[index].tolist()

                polygon = (
                    polygons[index].tolist()
                    if index < len(polygons)
                    else []
                )

                detections.append({
                    "class_id": class_id,
                    "class_name": result.names[class_id],
                    "confidence": round(confidence, 4),
                    "bounding_box": coordinates,
                    "segmentation_polygon": polygon,
                })

        return {
            "success": True,
            "filename": Path(file.filename or "image").name,
            "detection_count": len(detections),
            "detections": detections,
        }

    except HTTPException:
        raise
    except Exception:
        logger.exception("Prediction failed.")
        raise HTTPException(
            status_code=500,
            detail="Image prediction failed.",
        )
    finally:
        await file.close()
