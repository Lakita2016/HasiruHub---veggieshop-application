import os
import re
import uuid
from werkzeug.utils import secure_filename
from flask import current_app


def allowed_file(filename: str) -> bool:
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in current_app.config["ALLOWED_EXTENSIONS"]


def save_upload(file_storage) -> str | None:
    """Save an uploaded image and return the public URL path."""
    if not file_storage or file_storage.filename == "":
        return None
    if not allowed_file(file_storage.filename):
        return None
    fname = secure_filename(file_storage.filename)
    ext = fname.rsplit(".", 1)[1].lower()
    unique = f"{uuid.uuid4().hex}.{ext}"
    path = os.path.join(current_app.config["UPLOAD_FOLDER"], unique)
    file_storage.save(path)
    return f"/static/uploads/{unique}"


def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-")


def compute_delivery(subtotal: float) -> float:
    if subtotal >= current_app.config["FREE_DELIVERY_THRESHOLD"]:
        return 0.0
    return current_app.config["DELIVERY_CHARGE"]
