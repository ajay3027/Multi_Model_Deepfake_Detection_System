
"""
UPGRADED models.py
Fully compatible with existing backend2 project

Features:
- Keeps all old tables/columns working
- Adds optional professional fields
- Better indexes
- Safe for current routes
"""

from datetime import datetime
import enum

from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    Float,
    Boolean,
    ForeignKey,
    Text
)
from sqlalchemy.orm import relationship

# ---------------------------------------------------
# IMPORT BASE
# ---------------------------------------------------
try:
    from .database import Base
except:
    from database import Base


# ---------------------------------------------------
# USER
# ---------------------------------------------------
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)

    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    # relationship
    detections = relationship(
        "Detection",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<User id={self.id} email={self.email}>"



# ---------------------------------------------------
# ENUMS (kept compatible)
# ---------------------------------------------------
class DecisionType(str, enum.Enum):
    REAL = "real"
    AUTHENTIC = "authentic"
    UNCERTAIN = "uncertain"
    FAKE = "fake"


class DetectionType(str, enum.Enum):
    FACE = "face"
    AUDIO = "audio"
    IMAGE = "image"
    VIDEO = "video"
    DOCUMENT = "document"



# ---------------------------------------------------
# DETECTIONS
# ---------------------------------------------------
class Detection(Base):
    __tablename__ = "detections"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        index=True,
        nullable=False
    )

    # -----------------------------------------------
    # OLD COMPATIBLE FIELDS
    # -----------------------------------------------
    type = Column(String(50), index=True)          # face/audio/image...
    decision = Column(String(50), index=True)      # fake/real/etc
    confidence = Column(String(50), nullable=True)
    confidence_float = Column(Float, nullable=True)

    file_name = Column(String(255), nullable=True)
    file_path = Column(String(500), nullable=True)
    file_size = Column(Integer, nullable=True)

    details = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    # -----------------------------------------------
    # NEW OPTIONAL FIELDS
    # -----------------------------------------------
    risk_level = Column(String(50), nullable=True)
    model_used = Column(String(100), nullable=True)
    processing_time = Column(Float, nullable=True)
    verdict_reason = Column(Text, nullable=True)
    fake_probability = Column(Float, nullable=True)
    real_probability = Column(Float, nullable=True)

    # relationship
    user = relationship("User", back_populates="detections")

    def __repr__(self):
        return (
            f"<Detection id={self.id} "
            f"user_id={self.user_id} "
            f"type={self.type} "
            f"decision={self.decision}>"
        )



# ---------------------------------------------------
# INFERENCE LOGS
# ---------------------------------------------------
class InferenceLog(Base):
    __tablename__ = "inference_logs"

    id = Column(Integer, primary_key=True, index=True)

    detection_id = Column(
        Integer,
        ForeignKey("detections.id"),
        nullable=True
    )

    model_type = Column(String(50))
    model_name = Column(String(100))

    input_size = Column(String(100), nullable=True)
    output = Column(Text, nullable=True)

    inference_time = Column(Float, nullable=True)
    gpu_used = Column(Boolean, default=False)

    success = Column(Boolean, default=True)
    error_message = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    def __repr__(self):
        return (
            f"<InferenceLog id={self.id} "
            f"model={self.model_type} "
            f"success={self.success}>"
        )



# ---------------------------------------------------
# TRAINING LOGS
# ---------------------------------------------------
class TrainingLog(Base):
    __tablename__ = "training_logs"

    id = Column(Integer, primary_key=True, index=True)

    model_type = Column(String(50))
    model_name = Column(String(100))

    dataset_path = Column(String(500), nullable=True)
    dataset_size = Column(Integer, nullable=True)

    batch_size = Column(Integer, nullable=True)
    epochs = Column(Integer, nullable=True)
    learning_rate = Column(Float, nullable=True)

    final_accuracy = Column(Float, nullable=True)
    final_loss = Column(Float, nullable=True)

    training_time_seconds = Column(Float, nullable=True)

    success = Column(Boolean, default=True)
    error_message = Column(Text, nullable=True)

    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return (
            f"<TrainingLog id={self.id} "
            f"model={self.model_type} "
            f"success={self.success}>"
        )



# ---------------------------------------------------
# QUICK INIT
# ---------------------------------------------------
if __name__ == "__main__":
    try:
        from .database import init_db
    except:
        from database import init_db

    init_db()
    print("Database models initialized successfully.")
