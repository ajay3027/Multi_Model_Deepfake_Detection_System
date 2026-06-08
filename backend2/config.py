"""
Configuration file for Backend2
Customize training parameters, paths, and model settings
"""

import os
from pathlib import Path

# ==========================================
# DIRECTORY CONFIGURATION
# ==========================================

# Project directories
PROJECT_DIR = Path(__file__).parent.parent
BACKEND2_DIR = Path(__file__).parent
DATASETS_DIR = PROJECT_DIR / 'datasets'
MODELS_DIR = BACKEND2_DIR / 'models'
UPLOADS_DIR = PROJECT_DIR / 'uploads'
LOGS_DIR = BACKEND2_DIR / 'logs'

# Dataset directories
FACE_DATASET_DIR = DATASETS_DIR / 'face'
AUDIO_DATASET_DIR = DATASETS_DIR / 'audio'
IMAGE_DATASET_DIR = DATASETS_DIR / 'image'
VIDEO_DATASET_DIR = DATASETS_DIR / 'video'

# Model paths
FACE_MODEL_PATH = MODELS_DIR / 'face_detection_model.pth'
AUDIO_MODEL_PATH = MODELS_DIR / 'audio_detection_model.pth'
IMAGE_MODEL_PATH = MODELS_DIR / 'image_detection_model.pth'
VIDEO_MODEL_PATH = MODELS_DIR / 'video_detection_model.pth'

# ==========================================
# TRAINING CONFIGURATION
# ==========================================

# Face Model Training
FACE_TRAINING_CONFIG = {
    'batch_size': 32,
    'epochs': 50,
    'learning_rate': 0.001,
    'validation_split': 0.2,
    'input_size': 224,
    'num_classes': 2,
    'dropout_rate': 0.5,
    'early_stopping_patience': 10,
    'data_augmentation': True,
    'augmentation_params': {
        'rotation': 10,
        'horizontal_flip': True,
        'color_jitter': 0.2,
        'brightness_jitter': 0.2,
    }
}

# Audio Model Training
AUDIO_TRAINING_CONFIG = {
    'batch_size': 32,
    'epochs': 50,
    'learning_rate': 0.001,
    'validation_split': 0.2,
    'sample_rate': 16000,
    'n_mels': 32,
    'n_fft': 2048,
    'hop_length': 512,
    'num_classes': 2,
    'dropout_rate': 0.4,
    'early_stopping_patience': 10,
    'data_augmentation': True,
    'augmentation_params': {
        'time_shift': 0.1,
        'pitch_shift': True,
        'time_stretch': True,
    }
}

# Image Model Training
IMAGE_TRAINING_CONFIG = {
    'batch_size': 32,
    'epochs': 50,
    'learning_rate': 0.001,
    'validation_split': 0.2,
    'input_size': 256,
    'num_classes': 2,
    'dropout_rate': 0.5,
    'early_stopping_patience': 10,
    'data_augmentation': True,
    'augmentation_params': {
        'rotation': 10,
        'horizontal_flip': True,
        'color_jitter': 0.2,
    }
}

# ==========================================
# INFERENCE CONFIGURATION
# ==========================================

# Face Inference
FACE_INFERENCE_CONFIG = {
    'input_size': 224,
    'confidence_threshold': 0.5,
    'return_confidence': True,
    'normalize': True,
    'normalization_mean': [0.485, 0.456, 0.406],
    'normalization_std': [0.229, 0.224, 0.225],
}

# Audio Inference
AUDIO_INFERENCE_CONFIG = {
    'sample_rate': 16000,
    'n_mels': 32,
    'confidence_threshold': 0.5,
    'return_confidence': True,
    'mel_min_freq': 0,
    'mel_max_freq': 8000,
}

# Image Inference
IMAGE_INFERENCE_CONFIG = {
    'input_size': 256,
    'confidence_threshold': 0.5,
    'return_features': False,
    'normalize': True,
    'normalization_mean': [0.485, 0.456, 0.406],
    'normalization_std': [0.229, 0.224, 0.225],
}

# Video Inference
VIDEO_INFERENCE_CONFIG = {
    'sample_rate': 3,  # Process every 3rd frame
    'analyze_audio': True,
    'return_frames': False,
    'max_frames': 100,  # Limit frames for faster processing
    'min_faces_per_frame': 1,
}

# ==========================================
# SERVER CONFIGURATION
# ==========================================

# Flask server
SERVER_CONFIG = {
    'host': '0.0.0.0',
    'port': 5001,
    'debug': True,
    'workers': 4,
    'max_content_length': 500 * 1024 * 1024,  # 500MB
    'request_timeout': 300,  # 5 minutes
}

# Upload settings
UPLOAD_CONFIG = {
    'max_file_size': 500 * 1024 * 1024,  # 500MB
    'allowed_extensions': {
        'image': {'png', 'jpg', 'jpeg', 'gif', 'bmp'},
        'audio': {'wav', 'mp3', 'flac', 'm4a'},
        'video': {'mp4', 'avi', 'mov', 'mkv', 'webm'},
        'document': {'pdf', 'txt', 'docx', 'doc'}
    }
}

# ==========================================
# DEVICE CONFIGURATION
# ==========================================

# GPU/CPU
DEVICE_CONFIG = {
    'use_cuda': True,
    'cuda_device_id': 0,
    'mixed_precision': False,  # Use FP16 for faster training
    'num_workers': 4,  # DataLoader workers
}

# ==========================================
# LOGGING CONFIGURATION
# ==========================================

LOGGING_CONFIG = {
    'level': 'INFO',
    'log_file': LOGS_DIR / 'backend2.log',
    'max_bytes': 10 * 1024 * 1024,  # 10MB
    'backup_count': 5,
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
}

# ==========================================
# DATASET PATHS (Public Datasets)
# ==========================================

RECOMMENDED_DATASETS = {
    'face': [
        {
            'name': 'FaceForensics++',
            'url': 'https://github.com/ondyari/FaceForensics',
            'size': '150GB+',
            'samples': '1000 videos'
        },
        {
            'name': 'DFDC (DeepFake Detection Challenge)',
            'url': 'https://www.kaggle.com/c/deepfake-detection-challenge/data',
            'size': '470GB',
            'samples': '119,154 videos'
        },
        {
            'name': 'Celeb-DF',
            'url': 'https://github.com/yuezunli/celeb-deepfakeforensics',
            'size': '100GB+',
            'samples': '590 videos'
        }
    ],
    'audio': [
        {
            'name': 'ASVspoof 2021',
            'url': 'https://www.asvspoof.org/asvspoof2021/',
            'size': '50GB',
            'samples': '50,000+ audios'
        },
        {
            'name': 'VoxCeleb2',
            'url': 'http://www.robots.ox.ac.uk/~vgg/data/voxceleb2.html',
            'size': '110GB',
            'samples': '1M+ audio files'
        }
    ],
    'image': [
        {
            'name': 'StyleGAN Generated Images',
            'url': 'https://github.com/NVlabs/stylegan',
            'size': '50GB+',
            'samples': '100,000+ images'
        },
        {
            'name': 'RAISE (RAISed Images)',
            'url': 'http://mmlab.ie.cuhk.edu.hk/projects/RAISE/',
            'size': '25GB',
            'samples': '8000 real images'
        }
    ]
}

# ==========================================
# MODEL ARCHITECTURE PARAMETERS
# ==========================================

# Face CNN Architecture
FACE_CNN_PARAMS = {
    'num_classes': 2,
    'input_channels': 3,
    'conv_layers': [
        {'out_channels': 32, 'kernel_size': 3, 'padding': 1},
        {'out_channels': 64, 'kernel_size': 3, 'padding': 1},
        {'out_channels': 128, 'kernel_size': 3, 'padding': 1},
        {'out_channels': 256, 'kernel_size': 3, 'padding': 1},
    ],
    'fc_layers': [128, 64],
    'dropout_rate': 0.5,
    'batch_norm': True,
}

# Audio CNN Architecture
AUDIO_CNN_PARAMS = {
    'num_classes': 2,
    'input_channels': 1,
    'conv_layers': [
        {'out_channels': 32, 'kernel_size': 3, 'padding': 1},
        {'out_channels': 64, 'kernel_size': 3, 'padding': 1},
        {'out_channels': 128, 'kernel_size': 3, 'padding': 1},
    ],
    'fc_layers': [64, 32],
    'dropout_rate': 0.4,
    'batch_norm': True,
}

# Image CNN Architecture
IMAGE_CNN_PARAMS = {
    'num_classes': 2,
    'input_channels': 3,
    'conv_layers': [
        {'out_channels': 32, 'kernel_size': 3, 'padding': 1},
        {'out_channels': 64, 'kernel_size': 3, 'padding': 1},
        {'out_channels': 128, 'kernel_size': 3, 'padding': 1},
        {'out_channels': 256, 'kernel_size': 3, 'padding': 1},
        {'out_channels': 512, 'kernel_size': 3, 'padding': 1},
    ],
    'fc_layers': [256, 128],
    'dropout_rate': 0.5,
    'batch_norm': True,
}

# ==========================================
# UTILITY FUNCTIONS
# ==========================================

def create_directories():
    """Create all required directories"""
    dirs = [
        MODELS_DIR,
        DATASETS_DIR,
        FACE_DATASET_DIR / 'real',
        FACE_DATASET_DIR / 'fake',
        AUDIO_DATASET_DIR / 'real',
        AUDIO_DATASET_DIR / 'fake',
        IMAGE_DATASET_DIR / 'real',
        IMAGE_DATASET_DIR / 'fake',
        VIDEO_DATASET_DIR / 'real',
        VIDEO_DATASET_DIR / 'fake',
        UPLOADS_DIR,
        LOGS_DIR,
    ]
    
    for dir_path in dirs:
        dir_path.mkdir(parents=True, exist_ok=True)


def get_config_summary():
    """Get a summary of current configuration"""
    return {
        'directories': {
            'backend2': str(BACKEND2_DIR),
            'datasets': str(DATASETS_DIR),
            'models': str(MODELS_DIR),
            'uploads': str(UPLOADS_DIR),
        },
        'training': {
            'face_batch_size': FACE_TRAINING_CONFIG['batch_size'],
            'face_epochs': FACE_TRAINING_CONFIG['epochs'],
            'audio_batch_size': AUDIO_TRAINING_CONFIG['batch_size'],
            'audio_epochs': AUDIO_TRAINING_CONFIG['epochs'],
        },
        'server': {
            'host': SERVER_CONFIG['host'],
            'port': SERVER_CONFIG['port'],
        },
        'device': {
            'use_cuda': DEVICE_CONFIG['use_cuda'],
        }
    }


if __name__ == "__main__":
    # Setup directories on import
    create_directories()
    print("Configuration loaded and directories created!")
    print("Summary:", get_config_summary())
