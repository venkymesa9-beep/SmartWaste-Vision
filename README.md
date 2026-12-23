# SmartWaste Vision ♻️

**AI-powered waste detection and instance segmentation system**

SmartWaste Vision is a computer vision project designed to identify waste objects in images and estimate their visible boundaries using object detection and instance segmentation.

The project combines a YOLO segmentation model, a FastAPI backend, and a React frontend to provide an interactive waste analysis interface.

> **Project status:** MVP implemented. Model improvement and final validation are ongoing.

## Features

- Upload an image for waste analysis.
- Detect waste objects using a trained YOLO segmentation model.
- Display predicted waste categories and confidence scores.
- Visualize detected object boundaries.
- View detection counts and prediction results.
- Local frontend and backend integration.

## Supported Waste Categories

The current dataset contains 10 classes:

1. CigaretteButt
2. GlassBottle
3. MetalCans
4. OrganicWaste
5. PaperCardboard
6. PaperCup
7. PlasticBag
8. PlasticBottle
9. PlasticCup
10. Waste

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| AI framework | Ultralytics YOLO |
| Deep learning | PyTorch |
| Image processing | OpenCV, Pillow |
| Backend | FastAPI |
| Frontend | React |
| Frontend tooling | Vite |
| API server | Uvicorn |

## Dataset

The project uses the Roboflow WasteDataset V2.

- Images: 5,027
- Classes: 10
- Polygon annotations: 10,464
- Training images: 4,022
- Validation images: 503
- Test images: 502

Dataset source: [Roboflow WasteDataset V2](https://universe.roboflow.com/object-detection-b7spn/wastedataset/dataset/2)

Dataset license: CC BY 4.0. Review the dataset license and attribution requirements before redistributing dataset material.

## Initial Model Evaluation

The initial five-epoch smoke-test model was evaluated on the test split.

| Metric | Result |
|---|---:|
| Box Precision | 45.6% |
| Box Recall | 29.9% |
| Box mAP50 | 27.86% |
| Box mAP50-95 | 21.69% |
| Mask Precision | 45.1% |
| Mask Recall | 29.3% |
| Mask mAP50 | 27.16% |
| Mask mAP50-95 | 20.97% |

These are baseline results, not final model performance. Further training, dataset review and validation are required.

## Project Structure

```text
SmartWaste-Vision/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   └── schemas.py
│   └── requirements.txt
├── dataset/
│   └── dataset_audit/
├── documentation/
│   └── class_mapping_policy.md
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.js
├── training/
├── models/
├── results/
├── requirements.txt
├── project_config.yaml
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/venkymesa9-beep/SmartWaste-Vision.git
cd SmartWaste-Vision
```

### 2. Create a Python virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Python dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Prepare the trained model

The trained model weights are not included in this repository.

The backend expects the following file:

```text
results/training/yolo26n_seg_smoke_test/weights/best.pt
```

Obtain or recreate the trained weights before starting the backend. Do not assume the API will work without this file.

### 5. Start the backend

From the project root:

```powershell
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Backend health endpoint:

```text
http://127.0.0.1:8000/health
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 6. Install frontend dependencies

Open another terminal:

```powershell
cd frontend
npm install
```

### 7. Start the frontend

```powershell
npm run dev -- --host 127.0.0.1 --port 5173
```

Open:

```text
http://127.0.0.1:5173/
```

## Limitations

- The initial model has limited detection and segmentation performance.
- Some waste categories have relatively few training examples.
- Predictions depend on image quality, object visibility and training data.
- Confidence scores are not equivalent to prediction accuracy.
- The application is currently intended for local development and demonstration.

## Future Improvements

- Improve model performance through controlled experiments.
- Increase representation of underrepresented waste classes.
- Conduct further dataset annotation quality checks.
- Perform final independent test evaluation.
- Improve API reliability and error handling.
- Explore deployment after security and performance testing.

## Repository

[SmartWaste Vision — GitHub](https://github.com/venkymesa9-beep/SmartWaste-Vision)
