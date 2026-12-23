# ♻️ SmartWaste Vision

### AI-Powered Waste Detection and Instance Segmentation

SmartWaste Vision is a computer vision project that identifies waste objects in images and estimates their visible boundaries using object detection and instance segmentation.

The application combines a YOLO segmentation model, a FastAPI backend, and a React frontend to provide an interactive waste analysis experience.

> **Project Status:** MVP implemented. Model improvement and final validation are ongoing.

---

## Application Screenshots

### 1. Dashboard

![SmartWaste Vision Dashboard](documentation/screenshots/dashboard-empty-state.png)

### 2. Waste Detection and Segmentation Results

![SmartWaste Vision Detection Results](documentation/screenshots/detection-results.png)

The application displays detected objects, predicted waste categories, confidence scores, and segmentation boundaries.

---

## Features

- Upload images for waste analysis.
- Detect waste objects using a trained YOLO segmentation model.
- Identify predicted waste categories.
- Display prediction confidence scores.
- Visualize detected object boundaries using segmentation polygons.
- Show the total number of detected objects.
- Interactive web interface for image-based waste analysis.
- Local frontend and backend integration.

---

## Supported Waste Categories

The current dataset contains 10 waste categories:

| Class ID | Waste Category |
|---:|---|
| 0 | CigaretteButt |
| 1 | GlassBottle |
| 2 | MetalCans |
| 3 | OrganicWaste |
| 4 | PaperCardboard |
| 5 | PaperCup |
| 6 | PlasticBag |
| 7 | PlasticBottle |
| 8 | PlasticCup |
| 9 | Waste |

---

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Deep Learning Framework | PyTorch |
| AI Model Framework | Ultralytics YOLO |
| Computer Vision | OpenCV |
| Image Processing | Pillow |
| Backend Framework | FastAPI |
| API Server | Uvicorn |
| Frontend | React |
| Frontend Build Tool | Vite |
| Version Control | Git and GitHub |

---

## Dataset

The project uses **Roboflow WasteDataset V2**.

### Dataset Information

| Description | Count |
|---|---:|
| Total Images | 5,027 |
| Waste Categories | 10 |
| Polygon Annotations | 10,464 |
| Training Images | 4,022 |
| Validation Images | 503 |
| Test Images | 502 |

**Dataset source:**  
[Roboflow WasteDataset V2](https://universe.roboflow.com/object-detection-b7spn/wastedataset/dataset/2)

**Dataset license:** CC BY 4.0.

Review the original dataset license and attribution requirements before redistributing dataset material.

---

## Initial Model Evaluation

The initial YOLO26n-Seg smoke-test model was evaluated on the independent test split using 502 images.

### Bounding Box Metrics

| Metric | Result |
|---|---:|
| Precision | 45.6% |
| Recall | 29.9% |
| mAP50 | 27.86% |
| mAP50-95 | 21.69% |

### Segmentation Mask Metrics

| Metric | Result |
|---|---:|
| Precision | 45.1% |
| Recall | 29.3% |
| mAP50 | 27.16% |
| mAP50-95 | 20.97% |

**Evaluation notes:**

- These are initial baseline results from a five-epoch smoke test.
- mAP50 evaluates average precision at an IoU threshold of 0.50.
- mAP50-95 averages performance across IoU thresholds from 0.50 to 0.95.
- Confidence scores are not equivalent to prediction accuracy.
- Further training, dataset review, and evaluation are required before claiming production-level performance.

---

## Project Structure

```text
SmartWaste-Vision/
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   └── schemas.py
│   └── requirements.txt
│
├── documentation/
│   ├── screenshots/
│   │   ├── dashboard-empty-state.png
│   │   └── detection-results.png
│   └── class_mapping_policy.md
│
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.js
│
├── training/
│   ├── audit_dataset.py
│   ├── prepare_dataset.py
│   ├── train.py
│   ├── evaluate.py
│   └── validate_prepared_dataset.py
│
├── project_config.yaml
├── requirements.txt
└── README.md
```

---

## Installation and Setup

### Prerequisites

Install the following software:

- Python 3.10 or compatible version.
- Node.js and npm.
- Git.
- Visual Studio Code (recommended).

### 1. Clone the repository

```bash
git clone https://github.com/venkymesa9-beep/SmartWaste-Vision.git
cd SmartWaste-Vision
```

### 2. Create a Python virtual environment

```powershell
python -m venv .venv
```

Activate it in Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install backend dependencies

From the project root:

```powershell
python -m pip install -r requirements.txt
```

### 4. Prepare the trained model

**Important:** Model weights and dataset files are not included in this GitHub repository.

The backend expects the trained model at:

```text
results/training/yolo26n_seg_smoke_test/weights/best.pt
```

You must obtain or recreate the model weights and place the file at the expected location before starting the backend.

The training scripts and dataset preparation code are provided in the repository to support the development workflow.

### 5. Start the backend

Make sure your terminal is in the project root:

```powershell
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Backend URL:

```text
http://127.0.0.1:8000
```

Health check:

```text
http://127.0.0.1:8000/health
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 6. Install frontend dependencies

Open a second terminal:

```powershell
cd frontend
npm install
```

### 7. Start the frontend

```powershell
npm run dev -- --host 127.0.0.1 --port 5173
```

Open the application:

```text
http://127.0.0.1:5173/
```

Keep both backend and frontend terminals running while using the application.

---

## API Overview

The backend provides the following endpoints:

| Endpoint | Method | Purpose |
|---|---|---|
| `/` | GET | Backend status |
| `/health` | GET | Model and API health check |
| `/predict` | POST | Upload an image and obtain waste predictions |
| `/docs` | GET | Interactive API documentation |

The prediction endpoint accepts supported image uploads and returns detected object information, including predicted classes, confidence scores, bounding boxes, and segmentation polygons.

---

## Current Limitations

- Initial model performance is limited and requires further improvement.
- Some waste categories have relatively few training examples.
- Predictions depend on image quality, object visibility, and dataset representation.
- The `Waste` category requires further review to understand its visual diversity.
- Model weights and dataset files are not included in the public repository.
- The application is currently intended for local development and demonstration.
- The initial evaluation does not establish production readiness.

---

## Future Improvements

- Improve model performance through controlled training experiments.
- Increase representation of underrepresented waste categories.
- Improve dataset annotation quality.
- Investigate misclassifications between visually similar waste objects.
- Perform final independent model evaluation.
- Improve backend reliability and error handling.
- Explore deployment after appropriate security and performance testing.

---

## Contributing

Contributions, suggestions, and improvements are welcome.

1. Fork the repository.
2. Create a new feature branch.
3. Make your changes.
4. Test your changes.
5. Submit a pull request describing your contribution.

---

## License and Dataset Attribution

The dataset is sourced from Roboflow WasteDataset V2 and is identified as CC BY 4.0.

No separate software license has currently been selected for this project. Do not assume that the dataset license automatically applies to the project's source code.

---

## Repository

**GitHub:**  
https://github.com/venkymesa9-beep/SmartWaste-Vision

**Project:** SmartWaste Vision

**Goal:** Supporting waste identification and analysis through computer vision and AI.

---

*SmartWaste Vision — Towards a Cleaner and Greener Tomorrow.*