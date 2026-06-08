"""
Backend2 Integration Module
Provides unified interface for deepfake detection across the project
"""

import torch
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime

from .custom_face_model import FaceDetectionModel
from .custom_audio_model import AudioDetectionModel
from .custom_image_model import ImageDetectionModel
from .custom_video_model import VideoDetectionModel
from .custom_document_model import DocumentDetectionModel
from .database import SessionLocal, init_db
from .models import Detection, InferenceLog, User


logger = logging.getLogger(__name__)


class Backend2Integration:
    """
    Unified interface for Backend2 detection models
    Handles model loading, inference, and database logging
    """
    
    def __init__(self, models_dir: Optional[str] = None):
        """
        Initialize Backend2 integration
        
        Args:
            models_dir: Path to models directory (default: backend2/models/)
        """
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        logger.info(f"Using device: {self.device}")
        
        # Set models directory
        if models_dir is None:
            models_dir = Path(__file__).parent / 'models'
        else:
            models_dir = Path(models_dir)
        
        self.models_dir = models_dir
        self.models_dir.mkdir(exist_ok=True)
        
        # Initialize models
        logger.info("Loading models...")
        self.face_model = None
        self.audio_model = None
        self.image_model = None
        self.video_model = None
        self.document_model = None
        
        self._load_models()
        logger.info("Backend2 integration initialized!")
    
    def _load_models(self):
        """Load all detection models"""
        try:
            face_path = self.models_dir / 'face_detection_model.pth'
            if face_path.exists():
                self.face_model = FaceDetectionModel(str(face_path), device=self.device)
            else:
                logger.warning(f"Face model not found at {face_path}")
        except Exception as e:
            logger.error(f"Error loading face model: {e}")
        
        try:
            audio_path = self.models_dir / 'audio_detection_model.pth'
            if audio_path.exists():
                self.audio_model = AudioDetectionModel(str(audio_path), device=self.device)
            else:
                logger.warning(f"Audio model not found at {audio_path}")
        except Exception as e:
            logger.error(f"Error loading audio model: {e}")
        
        try:
            image_path = self.models_dir / 'image_detection_model.pth'
            if image_path.exists():
                self.image_model = ImageDetectionModel(str(image_path), device=self.device)
            else:
                logger.warning(f"Image model not found at {image_path}")
        except Exception as e:
            logger.error(f"Error loading image model: {e}")
        
        try:
            face_path = self.models_dir / 'face_detection_model.pth'
            audio_path = self.models_dir / 'audio_detection_model.pth'
            if face_path.exists() and audio_path.exists():
                self.video_model = VideoDetectionModel(
                    str(face_path),
                    str(audio_path),
                    device=self.device
                )
            else:
                logger.warning("Video model dependencies not found")
        except Exception as e:
            logger.error(f"Error loading video model: {e}")
        
        try:
            self.document_model = DocumentDetectionModel()
        except Exception as e:
            logger.error(f"Error loading document model: {e}")
    
    def detect_face(self, image_path: str, user_id: Optional[int] = None) -> Dict:
        """
        Detect deepfake in face image
        Saves result to database if user_id provided
        """
        if not self.face_model:
            raise RuntimeError("Face model not loaded")
        
        result = self.face_model.predict(image_path, return_confidence=True)
        
        if user_id:
            self._save_detection(user_id, 'face', image_path, result)
        
        return result
    
    def detect_audio(self, audio_path: str, user_id: Optional[int] = None) -> Dict:
        """
        Detect deepfake in audio
        Saves result to database if user_id provided
        """
        if not self.audio_model:
            raise RuntimeError("Audio model not loaded")
        
        result = self.audio_model.predict(audio_path, return_confidence=True)
        
        if user_id:
            self._save_detection(user_id, 'audio', audio_path, result)
        
        return result
    
    def detect_image(self, image_path: str, user_id: Optional[int] = None) -> Dict:
        """
        Detect deepfake in image
        Saves result to database if user_id provided
        """
        if not self.image_model:
            raise RuntimeError("Image model not loaded")
        
        result = self.image_model.predict(image_path, return_features=True)
        
        if user_id:
            self._save_detection(user_id, 'image', image_path, result)
        
        return result
    
    def detect_video(self, video_path: str, user_id: Optional[int] = None) -> Dict:
        """
        Detect deepfake in video
        Saves result to database if user_id provided
        """
        if not self.video_model:
            raise RuntimeError("Video model not loaded")
        
        result = self.video_model.predict(video_path, sample_rate=3)
        
        if user_id:
            self._save_detection(user_id, 'video', video_path, result)
        
        return result
    
    def detect_document(self, document_path: str, user_id: Optional[int] = None) -> Dict:
        """
        Detect document forgery/manipulation
        Saves result to database if user_id provided
        """
        if not self.document_model:
            raise RuntimeError("Document model not loaded")
        
        result = self.document_model.predict(document_path, return_details=True)
        
        if user_id:
            self._save_detection(user_id, 'document', document_path, result)
        
        return result
    
    def _save_detection(self, user_id: int, detection_type: str, 
                       file_path: str, result: Dict):
        """Save detection result to database"""
        try:
            db = SessionLocal()
            
            # Determine decision
            label = result.get('label', 'uncertain').lower()
            if 'deepfake' in label or 'fake' in label:
                decision = 'fake'
            elif 'authentic' in label or 'real' in label:
                decision = 'authentic'
            else:
                decision = 'uncertain'
            
            # Get confidence
            confidence = result.get('confidence', 0.0)
            confidence_str = str(round(confidence, 2))
            
            # Create detection record
            detection = Detection(
                user_id=user_id,
                type=detection_type,
                decision=decision,
                confidence=confidence_str,
                confidence_float=float(confidence),
                file_name=Path(file_path).name,
                file_path=file_path,
                details=str(result)
            )
            
            db.add(detection)
            db.commit()
            db.close()
            
            logger.info(f"Detection saved: {user_id} - {detection_type}")
        except Exception as e:
            logger.error(f"Error saving detection: {e}")
    
    def get_user_detections(self, user_id: int) -> List[Detection]:
        """Get all detections for a user"""
        db = SessionLocal()
        detections = db.query(Detection).filter(
            Detection.user_id == user_id
        ).all()
        db.close()
        return detections
    
    def get_detection_stats(self, user_id: int) -> Dict:
        """Get detection statistics for a user"""
        detections = self.get_user_detections(user_id)
        
        stats = {
            'total': len(detections),
            'by_type': {},
            'by_decision': {
                'fake': 0,
                'authentic': 0,
                'uncertain': 0,
                'real': 0
            }
        }
        
        for detection in detections:
            # Count by type
            det_type = detection.type
            if det_type not in stats['by_type']:
                stats['by_type'][det_type] = 0
            stats['by_type'][det_type] += 1
            
            # Count by decision
            decision = detection.decision.lower()
            if decision in stats['by_decision']:
                stats['by_decision'][decision] += 1
        
        return stats
    
    def log_inference(self, model_type: str, model_name: str, 
                     inference_time: float, success: bool = True,
                     error_message: Optional[str] = None,
                     detection_id: Optional[int] = None):
        """Log inference operation"""
        try:
            db = SessionLocal()
            
            log = InferenceLog(
                detection_id=detection_id,
                model_type=model_type,
                model_name=model_name,
                input_size="variable",
                output="{}",
                inference_time=inference_time,
                gpu_used=(self.device.type == 'cuda'),
                success=success,
                error_message=error_message
            )
            
            db.add(log)
            db.commit()
            db.close()
        except Exception as e:
            logger.error(f"Error logging inference: {e}")
    
    def health_check(self) -> Dict:
        """Check health of Backend2 system"""
        return {
            'status': 'healthy',
            'device': str(self.device),
            'models': {
                'face': self.face_model is not None,
                'audio': self.audio_model is not None,
                'image': self.image_model is not None,
                'video': self.video_model is not None,
                'document': self.document_model is not None,
            },
            'database': 'connected',
            'timestamp': datetime.utcnow().isoformat()
        }


# Global instance
_backend2_instance: Optional[Backend2Integration] = None


def get_backend2() -> Backend2Integration:
    """Get singleton Backend2 instance"""
    global _backend2_instance
    if _backend2_instance is None:
        _backend2_instance = Backend2Integration()
    return _backend2_instance


def initialize_backend2(models_dir: Optional[str] = None):
    """Initialize Backend2"""
    global _backend2_instance
    init_db()  # Initialize database
    _backend2_instance = Backend2Integration(models_dir)
    return _backend2_instance


if __name__ == "__main__":
    # Test integration
    logging.basicConfig(level=logging.INFO)
    backend2 = get_backend2()
    print(backend2.health_check())
