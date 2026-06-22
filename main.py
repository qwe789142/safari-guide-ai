# main.py
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from ultralytics import YOLO

from database import fetch_animal_guide_3nf, save_user_feedback
from messages import get_msg
from utils import is_allowed_image, make_safe_upload_filename, normalize_model_class

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / os.getenv("UPLOAD_DIR", "visitor_uploads")
STATIC_DIR = BASE_DIR / "static"
MODEL_PATH = BASE_DIR / os.getenv("MODEL_PATH", "models/best.pt")
CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.85"))
MAX_UPLOAD_SIZE_MB = 10

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Safari Guide AI - 生態園區智慧導覽後端")

cors_origins = os.getenv("CORS_ORIGINS", "*")
allow_origins = ["*"] if cors_origins.strip() == "*" else [origin.strip() for origin in cors_origins.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

model = YOLO(str(MODEL_PATH)) if MODEL_PATH.exists() else None

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
app.mount("/photos", StaticFiles(directory=str(UPLOAD_DIR)), name="photos")


@app.get("/")
async def serve_home():
    index_path = STATIC_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return {"status": "error", "message": "找不到 static/index.html"}


@app.post("/predict")
async def predict_image(file: UploadFile = File(...), lang: str = Query("zh")):
    if model is None:
        return {"status": "error", "message": get_msg("model_not_loaded", lang)}

    if not is_allowed_image(file.filename):
        return {"status": "error", "message": get_msg("invalid_file_type", lang)}

    file_bytes = await file.read()
    if len(file_bytes) > MAX_UPLOAD_SIZE_MB * 1024 * 1024:
        return {"status": "error", "message": get_msg("file_too_large", lang)}

    safe_filename = make_safe_upload_filename(file.filename)
    file_location = UPLOAD_DIR / safe_filename
    file_location.write_bytes(file_bytes)

    result = model(str(file_location), verbose=False)[0]
    if getattr(result, "probs", None) is None or result.probs.top1conf is None:
        return {"status": "unknown", "message": get_msg("recognition_failed", lang)}

    confidence = float(result.probs.top1conf.item())
    predicted_class = normalize_model_class(result.names[int(result.probs.top1)])

    if predicted_class == "unknown" or confidence < CONFIDENCE_THRESHOLD:
        return {"status": "unknown", "message": get_msg("species_not_found", lang)}

    guide_info = fetch_animal_guide_3nf(predicted_class, lang=lang)
    if not guide_info:
        return {"status": "success_but_no_info", "message": get_msg("no_description", lang)}

    return {
        "status": "success",
        "temp_file_path": str(file_location),
        "image_filename": safe_filename,
        "animal_eng": predicted_class,
        "confidence": f"{confidence * 100:.1f}%",
        "guide": guide_info,
    }


@app.get("/download/{filename}")
async def download_file(filename: str):
    safe_filename = Path(filename).name
    file_path = UPLOAD_DIR / safe_filename
    if not file_path.exists():
        return {"status": "error", "message": get_msg("file_not_found", "zh")}
    return FileResponse(path=str(file_path), media_type="application/octet-stream", filename=f"safari_{safe_filename}")


@app.post("/feedback")
async def user_feedback(
    file_path: str = Form(...),
    predicted_class: str = Form(...),
    is_correct: bool = Form(...),
    user_corrected_class: str | None = Form(None),
):
    final_user_label = normalize_model_class(predicted_class if is_correct else user_corrected_class)
    if not final_user_label:
        final_user_label = "unknown"

    save_user_feedback(file_path, normalize_model_class(predicted_class), final_user_label)
    return {"status": "thank_you", "message": get_msg("feedback_thanks", "zh")}
