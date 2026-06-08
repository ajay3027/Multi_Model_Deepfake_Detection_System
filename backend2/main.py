
# ===========================
# MAIN.PY PATCH (ChatGPT style)
# Replace your current main.py with this improved version
# ===========================

from flask import Flask, request, jsonify
from flask_cors import CORS
from pathlib import Path
import logging
import os
import cv2
import numpy as np
from datetime import datetime
import torch
from werkzeug.utils import secure_filename

# ---------------------------------------------------
# IMPORTS
# ---------------------------------------------------
try:
    from .custom_face_model import FaceDetectionModel
    from .custom_audio_model import AudioDetectionModel
    from .custom_image_model import ImageDetectionModel
    from .custom_video_model import VideoDetectionModel
    from .custom_document_model import DocumentDetectionModel
    from .openai_integration import LLMAnalyzer
    from .database import init_db
    from .auth import register_auth_routes
    from .user_routes import register_user_routes
    from .dashboard import register_dashboard_routes
except:
    from custom_face_model import FaceDetectionModel
    from custom_audio_model import AudioDetectionModel
    from custom_image_model import ImageDetectionModel
    from custom_video_model import VideoDetectionModel
    from custom_document_model import DocumentDetectionModel
    from openai_integration import LLMAnalyzer
    from database import init_db
    from auth import register_auth_routes
    from user_routes import register_user_routes
    from dashboard import register_dashboard_routes

# ---------------------------------------------------
# APP
# ---------------------------------------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"
    ).split(",")
    if origin.strip()
]

CORS(
    app,
    resources={r"/*": {"origins": allowed_origins}},
    expose_headers=["Content-Type", "Authorization"],
    supports_credentials=False
)

BASE = Path(__file__).parent
UPLOAD_FOLDER = BASE.parent / "uploads"
MODELS_FOLDER = BASE / "models"

UPLOAD_FOLDER.mkdir(exist_ok=True)
MODELS_FOLDER.mkdir(exist_ok=True)

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# ---------------------------------------------------
# INIT DB
# ---------------------------------------------------
init_db()

# ---------------------------------------------------
# REGISTER ROUTES
# ---------------------------------------------------
register_auth_routes(app)
register_user_routes(app)
register_dashboard_routes(app)

# ---------------------------------------------------
# MODELS
# ---------------------------------------------------
face_model = FaceDetectionModel(
    str(MODELS_FOLDER / "face_detection_model.pth"),
    DEVICE
)

audio_model = AudioDetectionModel(
    str(MODELS_FOLDER / "audio_detection_model.pth"),
    DEVICE
)

image_model = ImageDetectionModel(
    str(MODELS_FOLDER / "image_detection_model.pth"),
    str(MODELS_FOLDER / "face_detection_model.pth"),
    DEVICE
)

video_model = VideoDetectionModel(
    str(MODELS_FOLDER / "face_detection_model.pth"),
    str(MODELS_FOLDER / "audio_detection_model.pth"),
    DEVICE
)

document_model = DocumentDetectionModel()

# ChatGPT style analyzer
analyzer = LLMAnalyzer()

# ---------------------------------------------------
# HELPERS
# ---------------------------------------------------
ALLOWED = {
    "png","jpg","jpeg","gif",
    "mp4","avi","mov",
    "wav","mp3","flac","m4a",
    "txt","pdf","doc","docx"
}

def allowed_file(name):
    return isinstance(name, str) and "." in name and name.rsplit(".", 1)[1].lower() in ALLOWED


def save_file(file):
    if not file or not getattr(file, 'filename', None):
        return None, "No file"

    if not allowed_file(file.filename):
        return None, "Invalid file type"

    filename = secure_filename(file.filename)

    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

    path = UPLOAD_FOLDER / (
        datetime.now().strftime("%Y%m%d_%H%M%S_") + filename
    )

    file.save(str(path))
    return str(path), None


def get_uploaded_file():
    file = request.files.get('file')
    if not file or not getattr(file, 'filename', None):
        return None, None, "No file uploaded"

    path, err = save_file(file)
    return file, path, err


def enrich_with_ai(result, media_type, path):
    """
    Uses OpenAI/Gemini to generate human explanation
    """
    try:
        ai = analyzer.summarize_detection(
            result=result,
            media_type=media_type,
            file_path=path
        )

        result["ai_analysis"] = ai["summary"]
        result["analysis_model"] = ai["model"]

    except Exception as e:
        result["ai_analysis"] = "AI explanation unavailable."
        result["analysis_model"] = "fallback"

    return result


# ---------------------------------------------------
# HEALTH
# ---------------------------------------------------
@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "device": str(DEVICE),
        "llm_enabled": analyzer.is_enabled(),
        "provider": analyzer.provider
    })


# ---------------------------------------------------
# IMAGE
# ---------------------------------------------------
@app.route("/image/detect", methods=["POST"])
def detect_image():
    try:
        _, path, err = get_uploaded_file()
        if err:
            return jsonify({"error": err}), 400

        result = image_model.predict(path, True)
        result = enrich_with_ai(result, "image", path)

        return jsonify({
            "status": "success",
            "detection": result
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------------------------------------------
# FACE
# ---------------------------------------------------
@app.route("/face/detect", methods=["POST"])
def detect_face():
    try:
        _, path, err = get_uploaded_file()
        if err:
            return jsonify({"error": err}), 400

        img = cv2.imread(path)
        if img is None:
            return jsonify({"error": "Uploaded image could not be read"}), 400

        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        result = face_model.predict(img, True)
        result = enrich_with_ai(result, "face", path)

        return jsonify({
            "status": "success",
            "detection": result
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------------------------------------------
# AUDIO
# ---------------------------------------------------
@app.route("/audio/detect", methods=["POST"])
def detect_audio():
    try:
        _, path, err = get_uploaded_file()
        if err:
            return jsonify({"error": err}), 400

        result = audio_model.predict(path, True)
        result = enrich_with_ai(result, "audio", path)

        return jsonify({
            "status": "success",
            "detection": result
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------------------------------------------
# VIDEO
# ---------------------------------------------------
@app.route("/video/detect", methods=["POST"])
def detect_video():
    try:
        _, path, err = get_uploaded_file()
        if err:
            return jsonify({"error": err}), 400

        result = video_model.predict(
            path,
            sample_rate=3,
            analyze_audio=True,
            return_frames=False
        )

        result = enrich_with_ai(result, "video", path)

        return jsonify({
            "status": "success",
            "detection": result
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------------------------------------------
# DOCUMENT
# ---------------------------------------------------
@app.route("/document/detect", methods=["POST"])
def detect_document():
    try:
        _, path, err = get_uploaded_file()
        if err:
            return jsonify({"error": err}), 400

        result = document_model.predict(path, True)
        result = enrich_with_ai(result, "document", path)

        return jsonify({
            "status": "success",
            "detection": result
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------------------------------------------
# RUN
# ---------------------------------------------------
if __name__ == "__main__":
    logger.info("Starting Backend2 server...")
    app.run(
        host="0.0.0.0",
        port=5001,
        debug=True
    )
