from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from ultralytics import YOLO
import tempfile, os

app = FastAPI()

# Enable CORS (adjust origins in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve frontend files under /static
app.mount("/static", StaticFiles(directory="../frontend"), name="static")

# Serve index.html at root
@app.get("/")
def serve_index():
    return FileResponse("../frontend/index.html")

# Load YOLOv8m model (make sure yolov8m.pt is in your project root)
model = YOLO("yolov8m.pt")

@app.post("/predict/")
async def predict(file: UploadFile = File(...)):
    try:
        # Save upload to temp file
        suffix = os.path.splitext(file.filename)[1]
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name

        # Run inference
        results = model(tmp_path)
        os.remove(tmp_path)

        # No detections?
        if not results[0].boxes:
            return {"class": "Unknown", "confidence": 0.0}

        # Pick highest-confidence box
        best = max(results[0].boxes, key=lambda b: float(b.conf[0]))
        cls_id = int(best.cls[0])
        conf = float(best.conf[0])
        class_name = model.names[cls_id]

        return {"class": class_name, "confidence": round(conf, 3)}

    except Exception as e:
        return {"error": str(e)}
