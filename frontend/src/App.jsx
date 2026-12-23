import { useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";
const MAX_SIZE = 5 * 1024 * 1024;
const TYPES = ["image/jpeg", "image/png", "image/webp"];

function App() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState("");
  const [imageSize, setImageSize] = useState({ width: 0, height: 0 });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function handleFile(event) {
    const selected = event.target.files?.[0];
    if (!selected) return;

    setResult(null);
    setError("");

    if (!TYPES.includes(selected.type)) {
      setError("Select a JPEG, PNG or WebP image.");
      event.target.value = "";
      return;
    }

    if (selected.size > MAX_SIZE) {
      setError("Image must be 5 MB or smaller.");
      event.target.value = "";
      return;
    }

    if (preview) URL.revokeObjectURL(preview);

    setFile(selected);
    setPreview(URL.createObjectURL(selected));
    setImageSize({ width: 0, height: 0 });
  }

  async function predict() {
    if (!file || loading) return;

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch(`${API_URL}/predict`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Prediction failed.");
      }

      setResult(data);
    } catch (err) {
      setError(err.message || "Could not connect to the backend.");
    } finally {
      setLoading(false);
    }
  }

  const detections = result?.detections || [];
  const topDetection = detections.length
    ? [...detections].sort((a, b) => b.confidence - a.confidence)[0]
    : null;

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <div className="brand-icon">♻</div>
          <div>
            <h1>SmartWaste Vision</h1>
            <p>AI-powered waste detection and instance segmentation</p>
          </div>
        </div>
        <div className="model-status">
          <span className="status-dot" />
          YOLO26n-Seg
        </div>
      </header>

      <main>
        <section className="upload-card">
          <div className="upload-copy">
            <span className="upload-icon">＋</span>
            <div>
              <h2>Upload Waste Image</h2>
              <p>JPEG, PNG or WebP · Maximum 5 MB</p>
            </div>
          </div>

          <input
            id="waste-image"
            type="file"
            accept="image/jpeg,image/png,image/webp"
            onChange={handleFile}
          />

          <button
            className="detect-button"
            onClick={predict}
            disabled={!file || loading}
          >
            {loading ? "Analysing..." : "⌕  Detect Waste"}
          </button>
        </section>

        {error && <div className="error-message">{error}</div>}

        {file && (
          <section className="results-card">
            <div className="section-heading">
              <h2>{result ? "Detection Results" : "Image Preview"}</h2>
              {result && <span className="success-label">Analysis complete</span>}
            </div>

            <div className="results-layout">
              <div className="image-stage">
                <img
                  src={preview}
                  alt="Uploaded waste"
                  onLoad={(event) =>
                    setImageSize({
                      width: event.currentTarget.naturalWidth,
                      height: event.currentTarget.naturalHeight,
                    })
                  }
                />

                {result && imageSize.width > 0 && (
                  <svg
                    className="segmentation-layer"
                    viewBox={`0 0 ${imageSize.width} ${imageSize.height}`}
                    preserveAspectRatio="none"
                  >
                    {detections.map((item, index) => (
                      item.segmentation_polygon?.length >= 3 && (
                        <polygon
                          key={index}
                          points={item.segmentation_polygon
                            .map((point) => point.join(","))
                            .join(" ")}
                          fill="rgba(20, 190, 75, 0.28)"
                          stroke="#10c94b"
                          strokeWidth={Math.max(imageSize.width / 400, 2)}
                          vectorEffect="non-scaling-stroke"
                        />
                      )
                    ))}
                  </svg>
                )}
              </div>

              {result ? (
                <div className="result-details">
                  <div className="stat-grid">
                    <div className="stat-card">
                      <span>▣</span>
                      <strong>{result.detection_count}</strong>
                      <small>Objects detected</small>
                    </div>
                    <div className="stat-card">
                      <span>◎</span>
                      <strong>
                        {topDetection
                          ? `${(topDetection.confidence * 100).toFixed(2)}%`
                          : "0%"}
                      </strong>
                      <small>Highest confidence</small>
                    </div>
                  </div>

                  <div className="object-card">
                    <div className="object-heading">
                      <span className="recycle-symbol">♻</span>
                      <div>
                        <small>Detected object</small>
                        <h3>
                          {topDetection
                            ? topDetection.class_name
                            : "No object detected"}
                        </h3>
                      </div>
                    </div>

                    {topDetection && (
                      <>
                        <p>Class ID: {topDetection.class_id}</p>
                        <p>
                          Confidence: {(topDetection.confidence * 100).toFixed(2)}%
                        </p>
                        <p>
                          Segmentation points:{" "}
                          {topDetection.segmentation_polygon?.length || 0}
                        </p>
                      </>
                    )}
                  </div>

                  {detections.length > 1 && (
                    <div className="all-detections">
                      <h3>All detected objects</h3>
                      {detections.map((item, index) => (
                        <p key={index}>
                          {item.class_name} — {(item.confidence * 100).toFixed(2)}%
                        </p>
                      ))}
                    </div>
                  )}
                </div>
              ) : (
                <div className="preview-message">
                  <span>♻</span>
                  <h3>Image ready for analysis</h3>
                  <p>Click Detect Waste to analyse this image.</p>
                </div>
              )}
            </div>
          </section>
        )}
      </main>

      <footer>
        <strong>♻ Cleaner City. Greener Tomorrow.</strong>
        <span>SmartWaste Vision · YOLO26n-Seg</span>
      </footer>
    </div>
  );
}

export default App;
