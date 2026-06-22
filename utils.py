# utils.py
from pathlib import Path
from uuid import uuid4

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

MODEL_CLASS_ALIASES = {
    "butterfly": "butterfly",
    "butterflies": "butterfly",
    "cat": "cat",
    "cats": "cat",
    "cow": "cow",
    "cows": "cow",
    "dog": "dog",
    "dogs": "dog",
    "elephant": "elephant",
    "elephants": "elephant",
    "hen": "hen",
    "hens": "hen",
    "horse": "horse",
    "horses": "horse",
    "monkey": "monkey",
    "monkeys": "monkey",
    "panda": "panda",
    "pandas": "panda",
    "sheep": "sheep",
    "spider": "spider",
    "spiders": "spider",
    "squirrel": "squirrel",
    "squirrels": "squirrel",
    "other": "other",
    "unknown": "unknown",
}


def normalize_model_class(class_name: str | None) -> str:
    """Convert model output class names to database-friendly class keys."""
    if not class_name:
        return "unknown"
    key = class_name.strip().lower().replace(" ", "_").replace("-", "_")
    return MODEL_CLASS_ALIASES.get(key, key)


def is_allowed_image(filename: str | None) -> bool:
    """Allow only common image formats for upload endpoints."""
    if not filename:
        return False
    return Path(filename).suffix.lower() in ALLOWED_IMAGE_EXTENSIONS


def make_safe_upload_filename(original_filename: str) -> str:
    """Generate a unique safe filename and preserve the image extension."""
    suffix = Path(original_filename).suffix.lower()
    if suffix not in ALLOWED_IMAGE_EXTENSIONS:
        suffix = ".jpg"
    return f"{uuid4().hex}{suffix}"
