"""
Backend2: Custom Trained Models for Deepfake Detection
No pretrained models - all models trained from scratch using provided datasets
"""

# Detection Models
from .custom_face_model import FaceDetectionModel, CustomFaceDetectionCNN
from .custom_audio_model import AudioDetectionModel, CustomAudioDetectionCNN
from .custom_image_model import ImageDetectionModel, CustomImageDetectionCNN
from .custom_video_model import VideoDetectionModel
from .custom_document_model import DocumentDetectionModel

# Integration Layer
from .integration import Backend2Integration, get_backend2, initialize_backend2

# Database
from .database import SessionLocal, init_db, Base, engine

# Models
from .models import User, Detection, InferenceLog, TrainingLog

__version__ = '1.0.0'
__author__ = 'Deepfake Detection Team'

__all__ = [
    # Models
    'FaceDetectionModel',
    'AudioDetectionModel',
    'ImageDetectionModel',
    'VideoDetectionModel',
    'DocumentDetectionModel',
    # Custom CNNs
    'CustomFaceDetectionCNN',
    'CustomAudioDetectionCNN',
    'CustomImageDetectionCNN',
    # Integration
    'Backend2Integration',
    'get_backend2',
    'initialize_backend2',
    # Database
    'SessionLocal',
    'init_db',
    'Base',
    'engine',
    # Models
    'User',
    'Detection',
    'InferenceLog',
    'TrainingLog',
]
