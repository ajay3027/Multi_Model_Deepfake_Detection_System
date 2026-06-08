"""
Backend2 Usage Examples
Common usage patterns and workflows
"""

# ============================================================
# EXAMPLE 1: Simple Inference Using Integration Layer
# ============================================================
print("=" * 60)
print("EXAMPLE 1: Simple Inference with Backend2")
print("=" * 60)

from backend2 import get_backend2

# Get Backend2 instance (loads all models)
backend2 = get_backend2()

# Detect deepfake in a face image
result = backend2.detect_face('path/to/face.jpg')
print(f"Face Detection: {result['label']} (confidence: {result['confidence']})")

# Detect deepfake in audio
result = backend2.detect_audio('path/to/audio.wav')
print(f"Audio Detection: {result['label']} (confidence: {result['confidence']})")

# Detect deepfake in image
result = backend2.detect_image('path/to/image.jpg')
print(f"Image Detection: {result['label']} (confidence: {result['confidence']})")

# Detect deepfake in video
result = backend2.detect_video('path/to/video.mp4')
print(f"Video Detection: {result['label']} (confidence: {result['confidence']})")


# ============================================================
# EXAMPLE 2: Inference with User Tracking (Database Save)
# ============================================================
print("\n" + "=" * 60)
print("EXAMPLE 2: Inference with User Tracking")
print("=" * 60)

from backend2 import get_backend2, SessionLocal
from backend2.models import User, Detection

backend2 = get_backend2()
db = SessionLocal()

# Get or create user
user = db.query(User).filter(User.email == 'user@example.com').first()
if not user:
    user = User(email='user@example.com', hashed_password='hashed_pwd')
    db.add(user)
    db.commit()

# Run detection with user tracking
result = backend2.detect_image('sample.jpg', user_id=user.id)
print(f"Detection saved for user {user.email}")

# Get user's detections
detections = backend2.get_user_detections(user.id)
print(f"User has {len(detections)} detections")

# Get user's stats
stats = backend2.get_detection_stats(user.id)
print(f"Detection stats: {stats}")

db.close()


# ============================================================
# EXAMPLE 3: Training a Face Detection Model
# ============================================================
print("\n" + "=" * 60)
print("EXAMPLE 3: Training Models")
print("=" * 60)

from backend2.training import train_face_model, train_audio_model

# Train face model on your dataset
# Expected structure:
# datasets/face/
#   ├── real/ (1000+ real face images)
#   └── fake/ (1000+ deepfake face images)

history = train_face_model(
    data_dir='datasets/face',
    output_path='backend2/models/face_detection_model.pth',
    batch_size=32,
    epochs=50,
    val_split=0.2
)

print(f"Training complete!")
print(f"Final train accuracy: {history['train_accs'][-1]:.4f}")
print(f"Final val accuracy: {history['val_accs'][-1]:.4f}")


# ============================================================
# EXAMPLE 4: Direct Model Usage (Without Integration)
# ============================================================
print("\n" + "=" * 60)
print("EXAMPLE 4: Direct Model Usage")
print("=" * 60)

import torch
from backend2 import FaceDetectionModel, AudioDetectionModel

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Face model
face_model = FaceDetectionModel('backend2/models/face_detection_model.pth', device=device)
face_result = face_model.predict('face.jpg', return_confidence=True)
print(f"Face: {face_result['label']} ({face_result['confidence']:.2%})")

# Audio model
audio_model = AudioDetectionModel('backend2/models/audio_detection_model.pth', device=device)
audio_result = audio_model.predict('audio.wav', return_confidence=True)
print(f"Audio: {audio_result['label']} ({audio_result['confidence']:.2%})")


# ============================================================
# EXAMPLE 5: Batch Processing
# ============================================================
print("\n" + "=" * 60)
print("EXAMPLE 5: Batch Processing")
print("=" * 60)

from pathlib import Path
from backend2 import get_backend2

backend2 = get_backend2()

# Get all images in a directory
image_dir = Path('uploads')
images = list(image_dir.glob('*.jpg'))

# Process all images
results = []
for image_path in images:
    try:
        result = backend2.detect_image(str(image_path))
        results.append({
            'file': image_path.name,
            'label': result['label'],
            'confidence': result['confidence']
        })
    except Exception as e:
        print(f"Error processing {image_path.name}: {e}")

print(f"Processed {len(results)} images")
for r in results:
    print(f"  {r['file']}: {r['label']} ({r['confidence']:.2%})")


# ============================================================
# EXAMPLE 6: Server with Flask Integration
# ============================================================
print("\n" + "=" * 60)
print("EXAMPLE 6: Flask Server Integration")
print("=" * 60)

# See backend2/main.py for complete Flask server example
# Run: python backend2/main.py
# Server will be available at http://localhost:5001

example_flask_code = """
from flask import Flask, request, jsonify
from backend2 import get_backend2, initialize_backend2

app = Flask(__name__)
initialize_backend2()
backend2 = get_backend2()

@app.route('/api/detect/image', methods=['POST'])
def detect_image():
    file = request.files['file']
    file.save('temp.jpg')
    result = backend2.detect_image('temp.jpg')
    return jsonify(result)

@app.route('/health', methods=['GET'])
def health():
    return jsonify(backend2.health_check())

if __name__ == '__main__':
    app.run(port=5001)
"""

print(example_flask_code)


# ============================================================
# EXAMPLE 7: Health Check and System Status
# ============================================================
print("\n" + "=" * 60)
print("EXAMPLE 7: Health Check")
print("=" * 60)

from backend2 import get_backend2

backend2 = get_backend2()
health = backend2.health_check()

print(f"Status: {health['status']}")
print(f"Device: {health['device']}")
print(f"Models loaded:")
for model_name, is_loaded in health['models'].items():
    status = "✓" if is_loaded else "✗"
    print(f"  {status} {model_name}")


# ============================================================
# EXAMPLE 8: Custom Configuration
# ============================================================
print("\n" + "=" * 60)
print("EXAMPLE 8: Custom Configuration")
print("=" * 60)

from backend2 import config

# Access configuration
print(f"Models directory: {config.MODELS_DIR}")
print(f"Datasets directory: {config.DATASETS_DIR}")
print(f"Face model input size: {config.FACE_TRAINING_CONFIG['input_size']}")
print(f"Training epochs: {config.FACE_TRAINING_CONFIG['epochs']}")

# Create custom directories
config.create_directories()
print("All directories created!")


# ============================================================
# EXAMPLE 9: Error Handling
# ============================================================
print("\n" + "=" * 60)
print("EXAMPLE 9: Error Handling")
print("=" * 60)

from backend2 import get_backend2

backend2 = get_backend2()

try:
    # Try to detect with non-existent file
    result = backend2.detect_face('nonexistent.jpg')
except FileNotFoundError as e:
    print(f"File not found: {e}")
except RuntimeError as e:
    print(f"Model not loaded: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")


# ============================================================
# EXAMPLE 10: Database Operations
# ============================================================
print("\n" + "=" * 60)
print("EXAMPLE 10: Database Operations")
print("=" * 60)

from backend2 import SessionLocal, User, Detection
from datetime import datetime, timedelta

db = SessionLocal()

# Get all users
users = db.query(User).all()
print(f"Total users: {len(users)}")

# Get detections from last 24 hours
yesterday = datetime.utcnow() - timedelta(days=1)
recent_detections = db.query(Detection).filter(
    Detection.created_at > yesterday
).all()
print(f"Detections in last 24h: {len(recent_detections)}")

# Count fake detections
fake_detections = db.query(Detection).filter(
    Detection.decision == 'fake'
).count()
print(f"Total fakes detected: {fake_detections}")

db.close()


# ============================================================
# SUMMARY
# ============================================================
print("\n" + "=" * 60)
print("BACKEND2 USAGE SUMMARY")
print("=" * 60)

summary = """
Quick Start:
  1. from backend2 import get_backend2
  2. backend2 = get_backend2()
  3. result = backend2.detect_image('file.jpg')

Training:
  from backend2.training import train_face_model
  train_face_model('datasets/face', 'models/face.pth')

Database:
  from backend2 import SessionLocal, User, Detection
  db = SessionLocal()
  users = db.query(User).all()

Server:
  python backend2/main.py    # Flask on port 5001

Configuration:
  from backend2 import config
  config.create_directories()

Health Check:
  backend2.health_check()

For more info: See backend2/README.md
"""

print(summary)
